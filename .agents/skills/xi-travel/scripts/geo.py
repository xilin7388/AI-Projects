#!/usr/bin/env python3
"""
/xi-travel geo & routing CLI (standard-library Python 3 only).

Subcommands:
  geocode         Geocode a target address/place via OpenStreetMap Nominatim.
  reverse         Reverse-geocode a (lat, lng) into "Near <road>, <town>".
  extract-coords  Extract Airbnb approximate (lat, lng) within a bounding box.
  route           Compute OSRM driving distance, time, bearing & seasonal check.
  enrich          Enrich a trip scan JSON (reverse-geocode once + route to all targets).
  add-target      Add a new target to an enriched JSON without re-scraping Airbnb.
"""

import argparse
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

USER_AGENT = "xi-travel/2.0"
CACHE_DIR = Path.home() / ".cache" / "xi-travel"
NOMINATIM_CACHE_FILE = CACHE_DIR / "nominatim_cache.json"
SEASONAL_ROADS_FILE = Path(__file__).resolve().parent / "seasonal_roads.json"
NON_DRIVABLE_OSM_CLASSES = {"aerialway", "natural", "leisure", "mountain_pass", "waterway"}
ROAD_SNAP_WARN_METERS = 300.0

_last_nominatim_call = 0.0


def load_json(path: Path, default=None):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {} if default is None else default


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_seasonal_config() -> dict:
    return load_json(
        SEASONAL_ROADS_FILE,
        default={
            "min_avg_mph_threshold": 20.0,
            "road_name_keywords": [
                "Notch",
                "Gap",
                "Pass",
                "Forest Rd",
                "Forest Road",
                "Class 4",
                "Seasonal",
            ],
            "known_seasonal_roads": [],
        },
    )


def http_get_json(url: str, timeout: int = 15, rate_limit_nominatim: bool = False):
    global _last_nominatim_call
    if rate_limit_nominatim:
        elapsed = time.time() - _last_nominatim_call
        if elapsed < 1.05:
            time.sleep(1.05 - elapsed)
        _last_nominatim_call = time.time()

    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def haversine_miles(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r_miles = 3958.7613
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r_miles * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def compass_direction(from_lat: float, from_lng: float, to_lat: float, to_lng: float) -> str:
    """8-point compass bearing from target -> listing."""
    p1, p2 = math.radians(from_lat), math.radians(to_lat)
    dl = math.radians(to_lng - from_lng)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    deg = (math.degrees(math.atan2(y, x)) + 360.0) % 360.0
    dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    return dirs[int((deg + 22.5) // 45) % 8]


def gmaps_dir_url(origin_lat: float, origin_lng: float, dest_query: str) -> str:
    params = urllib.parse.urlencode(
        {
            "api": "1",
            "origin": f"{origin_lat:.5f},{origin_lng:.5f}",
            "destination": dest_query,
        }
    )
    return f"https://www.google.com/maps/dir/?{params}"


def check_osrm_road_snap(lat: float, lng: float) -> float | None:
    """Return distance in meters from (lat, lng) to nearest OSRM drivable road."""
    url = f"https://router.project-osrm.org/nearest/v1/driving/{lng:.6f},{lat:.6f}?number=1"
    try:
        data = http_get_json(url, timeout=10)
        wps = data.get("waypoints") or []
        if data.get("code") == "Ok" and wps:
            return round(float(wps[0].get("distance", 0.0)), 1)
    except Exception:
        return None
    return None


def geocode_place(query: str, label: str = "") -> dict:
    cache = load_json(NOMINATIM_CACHE_FILE, default={})
    key = f"search_v2::{query.strip().lower()}"
    if key in cache:
        hit = dict(cache[key])
        if label:
            hit["label"] = label
        return hit

    params = urllib.parse.urlencode({"q": query, "format": "json", "limit": "1"})
    url = f"https://nominatim.openstreetmap.org/search?{params}"
    results = http_get_json(url, rate_limit_nominatim=True)
    if not results:
        raise ValueError(f"No Nominatim result found for query: {query}")

    top = results[0]
    lat = round(float(top["lat"]), 6)
    lng = round(float(top["lon"]), 6)
    osm_class = top.get("class") or ""
    osm_type = top.get("type") or ""
    snap_m = check_osrm_road_snap(lat, lng)

    warnings = []
    if osm_class in NON_DRIVABLE_OSM_CLASSES:
        warnings.append(
            f"Nominatim matched non-drivable feature ({osm_class}/{osm_type}); verify against drivable drop-off/parking."
        )
    if snap_m is not None and snap_m > ROAD_SNAP_WARN_METERS:
        warnings.append(
            f"Resolved point is {snap_m:.0f}m off nearest drivable road (> {ROAD_SNAP_WARN_METERS:.0f}m); consider geocoding a street address or drop-off lot."
        )

    res = {
        "label": label or query.split(",")[0].strip(),
        "address": query,
        "matched_name": top.get("display_name", query),
        "lat": lat,
        "lng": lng,
        "osm_class": osm_class,
        "osm_type": osm_type,
        "road_snap_meters": snap_m,
    }
    if warnings:
        res["warning"] = " ".join(warnings)
    cache[key] = res
    save_json(NOMINATIM_CACHE_FILE, cache)
    return res


def reverse_geocode(lat: float, lng: float, fallback_town: str = "") -> str:
    cache = load_json(NOMINATIM_CACHE_FILE, default={})
    key = f"rev::{lat:.3f},{lng:.3f}"
    if key in cache:
        addr = cache[key]
    else:
        params = urllib.parse.urlencode(
            {"lat": f"{lat:.5f}", "lon": f"{lng:.5f}", "format": "json", "zoom": "17"}
        )
        url = f"https://nominatim.openstreetmap.org/reverse?{params}"
        try:
            data = http_get_json(url, rate_limit_nominatim=True)
            addr = data.get("address", {})
            cache[key] = addr
            save_json(NOMINATIM_CACHE_FILE, cache)
        except Exception:
            addr = {}

    road = (
        addr.get("road")
        or addr.get("hamlet")
        or addr.get("suburb")
        or addr.get("neighbourhood")
        or ""
    )
    town = (
        addr.get("town")
        or addr.get("village")
        or addr.get("city")
        or addr.get("municipality")
        or fallback_town
        or ""
    )
    if road and town:
        return f"Near {road}, {town}"
    if road:
        return f"Near {road}"
    if town:
        return f"Near {town}"
    return f"Approx. ({lat:.5f}, {lng:.5f})"


def extract_coords_from_text(text: str, bbox: dict | None = None) -> tuple[float, float] | None:
    pattern = re.compile(r'"(?:lat|latitude)":(-?\d+\.\d+),"(?:lng|longitude)":(-?\d+\.\d+)')
    for m in pattern.finditer(text):
        lat = float(m.group(1))
        lng = float(m.group(2))
        if bbox:
            if not (
                bbox["sw_lat"] <= lat <= bbox["ne_lat"]
                and bbox["sw_lng"] <= lng <= bbox["ne_lng"]
            ):
                continue
        return (round(lat, 5), round(lng, 5))
    return None


def check_seasonal_flags(
    step_names: list[str],
    miles: float,
    minutes: float,
    seasonal_cfg: dict,
) -> list[str]:
    flags = []
    min_mph = float(seasonal_cfg.get("min_avg_mph_threshold", 20.0))
    keywords = [k.lower() for k in seasonal_cfg.get("road_name_keywords", [])]
    known = seasonal_cfg.get("known_seasonal_roads", [])

    known_names = {}
    for entry in known:
        names = [entry["name"]] + entry.get("aliases", [])
        for n in names:
            known_names[n.lower()] = entry

    matched_roads = set()
    for road in step_names:
        r_low = road.lower()
        if not r_low:
            continue
        for k_low, entry in known_names.items():
            if k_low in r_low and entry["name"] not in matched_roads:
                matched_roads.add(entry["name"])
                flags.append(
                    f"Known seasonal road: {entry['name']} ({entry.get('region', '')}) — {entry.get('note', '')}"
                )
        for kw in keywords:
            if kw in r_low and road not in matched_roads:
                matched_roads.add(road)
                flags.append(f"Seasonal road keyword '{kw}' matched: {road}")

    if minutes > 0 and miles > 0:
        avg_mph = miles / (minutes / 60.0)
        if avg_mph < min_mph:
            flags.append(f"Low average speed ({avg_mph:.1f} mph < {min_mph:.0f} mph threshold)")

    return flags


def route_osrm(
    origin_lat: float,
    origin_lng: float,
    target: dict,
    winter: bool = False,
    via: tuple[float, float] | None = None,
    seasonal_cfg: dict | None = None,
) -> dict:
    t_lat, t_lng = float(target["lat"]), float(target["lng"])
    dest_query = target.get("address") or f"{t_lat:.5f},{t_lng:.5f}"
    direction = compass_direction(t_lat, t_lng, origin_lat, origin_lng)
    gmaps_url = gmaps_dir_url(origin_lat, origin_lng, dest_query)

    coords = [f"{origin_lng:.5f},{origin_lat:.5f}"]
    if via:
        coords.append(f"{via[1]:.5f},{via[0]:.5f}")
    coords.append(f"{t_lng:.5f},{t_lat:.5f}")

    url = (
        f"https://router.project-osrm.org/route/v1/driving/{';'.join(coords)}"
        "?overview=false&steps=true&alternatives=true"
    )
    try:
        data = http_get_json(url, timeout=15)
        if data.get("code") != "Ok" or not data.get("routes"):
            raise ValueError("OSRM returned no routes")
        route = data["routes"][0]
        miles = round(route["distance"] / 1609.344, 1)
        minutes = int(round(route["duration"] / 60.0))
        step_names = []
        for leg in route.get("legs", []):
            for step in leg.get("steps", []):
                name = (step.get("name") or "").strip()
                if name and name not in step_names:
                    step_names.append(name)

        seasonal_flags = []
        if winter:
            cfg = seasonal_cfg or load_seasonal_config()
            seasonal_flags = check_seasonal_flags(step_names, miles, minutes, cfg)

        return {
            "target_label": target["label"],
            "miles": miles,
            "minutes": minutes,
            "direction": direction,
            "estimated": False,
            "winter_route": bool(via),
            "seasonal_flags": seasonal_flags,
            "step_names": step_names[:20],
            "gmaps_url": gmaps_url,
        }
    except Exception as exc:
        straight = haversine_miles(origin_lat, origin_lng, t_lat, t_lng)
        est_miles = round(straight * 1.3, 1)
        est_minutes = max(1, int(round((est_miles / 35.0) * 60.0)))
        return {
            "target_label": target["label"],
            "miles": est_miles,
            "minutes": est_minutes,
            "direction": direction,
            "estimated": True,
            "winter_route": False,
            "seasonal_flags": [f"OSRM fallback (straight-line x1.3): {exc}"],
            "step_names": [],
            "gmaps_url": gmaps_url,
        }


def parse_bed_inventory(bed_breakdown: str) -> dict:
    """Parse room-by-room bed breakdown text into structured counts."""
    text = (bed_breakdown or "").strip()
    t = text.lower()
    kings = sum(int(m) for m in re.findall(r"(\d+)\s+king", t))
    queens = sum(int(m) for m in re.findall(r"(\d+)\s+queen", t))
    doubles = sum(int(m) for m in re.findall(r"(\d+)\s+(?:double|full)(?!\s+bunk)", t))
    bunks = sum(int(m) for m in re.findall(r"(\d+)\s+(?:twin-over-twin\s+|full-over-full\s+)?bunk", t))
    singles = sum(int(m) for m in re.findall(r"(\d+)\s+(?:single|twin|trundle)(?!-over)", t))
    sofas = sum(int(m) for m in re.findall(r"(\d+)\s+(?:sofa\s+bed|sleeper\s+sofa|pull[- ]out)", t))
    air_mattresses = sum(int(m) for m in re.findall(r"(\d+)\s+(?:air\s+mattress|floor\s+mattress|cot)", t))

    # Flag beds located in non-private / open areas (living room, common space, loft)
    open_area_beds = 0
    for seg in re.split(r"[;\n|]+", text):
        seg_l = seg.lower()
        if any(k in seg_l for k in ("living room", "living area", "common space", "loft", "den")):
            open_area_beds += sum(
                int(m)
                for m in re.findall(
                    r"(\d+)\s+(?:king|queen|double|full|single|twin|bunk|trundle)",
                    seg_l,
                )
            )

    big_beds = kings + queens + doubles
    real_spots = kings + queens + doubles + (bunks * 2) + singles
    return {
        "kings": kings,
        "queens": queens,
        "doubles": doubles,
        "bunks": bunks,
        "singles": singles,
        "sofas": sofas,
        "air_mattresses": air_mattresses,
        "big_beds": big_beds,
        "real_beds": real_spots,
        "open_area_beds": open_area_beds,
    }


def compute_capacity(
    item: dict,
    base_group: int = 6,
    stretch_group: int | None = None,
    max_shared_big_beds: int | None = None,
) -> dict:
    """Compute solo, comfortable, and stretch sleeping capacities + bath ratio."""
    if stretch_group is None:
        stretch_group = base_group + 4

    inv = item.get("beds_inventory") or parse_bed_inventory(item.get("bed_breakdown", ""))
    big_beds = inv.get("big_beds", item.get("big_beds") or 0)
    real_beds = inv.get("real_beds", 0)
    sofas = inv.get("sofas", 0)
    airbnb_max = item.get("airbnb_max_guests") or item.get("max_guests")

    # Solo (1 person per real bed, zero sharing, no sofas)
    sleeps_solo = real_beds

    # Comfortable (real beds, honoring max_shared_big_beds if set; else up to all big beds shared)
    shareable = big_beds if max_shared_big_beds is None else min(big_beds, max_shared_big_beds)
    sleeps_comfortable = real_beds + shareable

    # Max real beds capacity (all big beds shared by 2, bunks/singles 1 each)
    sleeps_real_max = real_beds + big_beds
    # Max stretch including sofa beds (each sofa counts as 1 comfortable adult spot)
    sleeps_with_sofa = sleeps_real_max + sofas

    if isinstance(airbnb_max, (int, float)) and airbnb_max > 0:
        cap_real = min(sleeps_real_max, int(airbnb_max)) if real_beds > 0 else int(airbnb_max)
        cap_stretch = min(sleeps_with_sofa, int(airbnb_max)) if real_beds > 0 else int(airbnb_max)
    else:
        cap_real = sleeps_real_max
        cap_stretch = sleeps_with_sofa

    if cap_real >= stretch_group:
        stretch_badge = f"Up to {cap_real} (real beds)"
    elif cap_stretch >= stretch_group:
        stretch_badge = f"Up to {cap_stretch} (w/ sofa)"
    elif cap_real > base_group:
        stretch_badge = f"Up to {cap_real} (real beds)"
    elif cap_stretch > base_group:
        stretch_badge = f"Up to {cap_stretch} (w/ sofa)"
    elif cap_stretch < base_group:
        stretch_badge = f"Max {cap_stretch} (< {base_group} needed)"
    else:
        stretch_badge = f"Max {cap_stretch} (base only)"

    baths = item.get("bathrooms")
    if baths is None:
        baths = item.get("baths")
    if isinstance(baths, str):
        bm = re.search(r"(\d+(?:\.\d+)?)", baths)
        baths = float(bm.group(1)) if bm else (0.5 if "half" in baths.lower() else None)
    if baths is None:
        for field in ("overview", "card_text", "notes", "title", "bed_breakdown"):
            val = item.get(field) or ""
            bm = re.search(r"(\d+(?:\.\d+)?)\s*(?:private\s+|shared\s+)?(?:baths?|ba\b)", str(val), re.I)
            if bm:
                baths = float(bm.group(1))
                break
            if re.search(r"\bhalf[- ]bath\b", str(val), re.I):
                baths = 0.5
                break
    baths_str = ""
    guests_per_bath = None
    if isinstance(baths, (int, float)) and baths > 0:
        baths = float(baths)
        guests_per_bath = round(base_group / baths, 1)
        b_disp = int(baths) if baths.is_integer() else baths
        baths_str = f"{b_disp} ({guests_per_bath:.1f}/bath)"

    return {
        "beds_inventory": inv,
        "big_beds": big_beds,
        "real_beds": real_beds,
        "sleeps_solo": sleeps_solo,
        "sleeps_comfortable": sleeps_comfortable,
        "sleeps_real_max": cap_real,
        "sleeps_stretch_max": cap_stretch,
        "stretch_badge": stretch_badge,
        "bathrooms": baths,
        "guests_per_bath": guests_per_bath,
        "baths_display": baths_str,
    }


def enrich_listings(data: dict, winter: bool = False) -> dict:
    targets = data.get("targets", [])
    listings = data.get("listings", [])
    trip = data.get("trip", {})
    filters = data.get("filters", {})
    base_group = int(trip.get("group_size") or 6)
    stretch_group = int(trip.get("stretch_group_size") or (base_group + 4))
    max_shared_big = filters.get("max_shared_big_beds")
    seasonal_cfg = load_seasonal_config()

    for item in listings:
        # Compute structured bed inventory & stretch capacity (backwards-compatible)
        if item.get("bed_breakdown") or item.get("beds_inventory"):
            cap = compute_capacity(
                item,
                base_group=base_group,
                stretch_group=stretch_group,
                max_shared_big_beds=max_shared_big,
            )
            item.setdefault("beds_inventory", cap["beds_inventory"])
            if item.get("big_beds") is None:
                item["big_beds"] = cap["big_beds"]
            item["real_beds"] = cap["real_beds"]
            item["sleeps_solo"] = cap["sleeps_solo"]
            item["sleeps_comfortable"] = cap["sleeps_comfortable"]
            item["sleeps_stretch_max"] = cap["sleeps_stretch_max"]
            item["stretch_badge"] = cap["stretch_badge"]
            if cap["baths_display"]:
                item["baths_display"] = cap["baths_display"]
                item["guests_per_bath"] = cap["guests_per_bath"]

        lat = item.get("lat")
        lng = item.get("lng")
        if lat is None or lng is None:
            continue
        lat = round(float(lat), 5)
        lng = round(float(lng), 5)
        item["lat"] = lat
        item["lng"] = lng
        item["est_gps"] = f"{lat:.5f}, {lng:.5f}"

        if not item.get("estimated_address"):
            item["estimated_address"] = reverse_geocode(lat, lng, item.get("location", ""))

        routes = item.get("routes", {})
        for t in targets:
            label = t["label"]
            if label not in routes:
                routes[label] = route_osrm(lat, lng, t, winter=winter, seasonal_cfg=seasonal_cfg)
        item["routes"] = routes

        if routes:
            nearest = min(routes.values(), key=lambda r: (r["minutes"], r["miles"]))
            item["nearest_target"] = f"{nearest['target_label']} (~{nearest['minutes']} min)"

    return data


def parse_bbox(raw: str | None) -> dict | None:
    if not raw:
        return None
    parts = [float(x.strip()) for x in raw.split(",")]
    if len(parts) != 4:
        raise ValueError("bbox must be sw_lat,sw_lng,ne_lat,ne_lng")
    return {"sw_lat": parts[0], "sw_lng": parts[1], "ne_lat": parts[2], "ne_lng": parts[3]}


def main() -> int:
    parser = argparse.ArgumentParser(description="/xi-travel geo & routing CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_geo = sub.add_parser("geocode", help="Geocode a target location")
    p_geo.add_argument("--query", required=True)
    p_geo.add_argument("--label", default="")

    p_rev = sub.add_parser("reverse", help="Reverse-geocode a lat/lng")
    p_rev.add_argument("--lat", type=float, required=True)
    p_rev.add_argument("--lng", type=float, required=True)
    p_rev.add_argument("--town", default="")

    p_ext = sub.add_parser("extract-coords", help="Extract Airbnb lat/lng from file")
    p_ext.add_argument("--file", required=True)
    p_ext.add_argument("--bbox", help="sw_lat,sw_lng,ne_lat,ne_lng")

    p_rt = sub.add_parser("route", help="Compute OSRM route from listing to target")
    p_rt.add_argument("--origin", required=True, help="lat,lng")
    p_rt.add_argument("--target-lat", type=float, required=True)
    p_rt.add_argument("--target-lng", type=float, required=True)
    p_rt.add_argument("--target-label", default="Primary")
    p_rt.add_argument("--target-address", default="")
    p_rt.add_argument("--via", help="Optional waypoint lat,lng for winter re-routing")
    p_rt.add_argument("--winter", action="store_true")

    p_enr = sub.add_parser("enrich", help="Enrich a trip scan JSON")
    p_enr.add_argument("--input", required=True)
    p_enr.add_argument("--output", required=True)
    p_enr.add_argument("--winter", action="store_true")

    p_add = sub.add_parser("add-target", help="Add a target to an enriched JSON (no re-scrape)")
    p_add.add_argument("--input", required=True)
    p_add.add_argument("--output", required=True)
    p_add.add_argument("--query", required=True)
    p_add.add_argument("--label", required=True)
    p_add.add_argument("--winter", action="store_true")

    args = parser.parse_args()

    if args.cmd == "geocode":
        print(json.dumps(geocode_place(args.query, args.label), indent=2))
    elif args.cmd == "reverse":
        print(json.dumps({"estimated_address": reverse_geocode(args.lat, args.lng, args.town)}, indent=2))
    elif args.cmd == "extract-coords":
        text = Path(args.file).read_text(encoding="utf-8", errors="ignore")
        coords = extract_coords_from_text(text, parse_bbox(args.bbox))
        print(json.dumps({"lat": coords[0], "lng": coords[1]} if coords else None, indent=2))
    elif args.cmd == "route":
        o_lat, o_lng = [float(x.strip()) for x in args.origin.split(",")]
        via = tuple(float(x.strip()) for x in args.via.split(",")) if args.via else None
        target = {
            "label": args.target_label,
            "address": args.target_address or f"{args.target_lat},{args.target_lng}",
            "lat": args.target_lat,
            "lng": args.target_lng,
        }
        print(json.dumps(route_osrm(o_lat, o_lng, target, winter=args.winter, via=via), indent=2))
    elif args.cmd == "enrich":
        data = load_json(Path(args.input))
        enriched = enrich_listings(data, winter=args.winter)
        save_json(Path(args.output), enriched)
        print(json.dumps({"status": "ok", "listings": len(enriched.get("listings", []))}))
    elif args.cmd == "add-target":
        data = load_json(Path(args.input))
        new_target = geocode_place(args.query, args.label)
        targets = data.setdefault("targets", [])
        if not any(t["label"] == new_target["label"] for t in targets):
            targets.append(new_target)
        enriched = enrich_listings(data, winter=args.winter)
        save_json(Path(args.output), enriched)
        print(json.dumps({"status": "ok", "added_target": new_target}, indent=2))

    return 0


if __name__ == "__main__":
    sys.exit(main())
