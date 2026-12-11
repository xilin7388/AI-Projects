#!/usr/bin/env python3
"""Zero-dependency helper for the xi-restaurant-scout Antigravity skill.

Combines gosom/google-maps-scraper (Fast Mode) with optional spatial tagging
against ngshiheng/michelin-my-maps (auto-refreshed monthly) and walkable
secondary venue pairing (e.g., cocktail/sake/wine bars near dinner spots).
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

CACHE_DIR = Path.home() / ".cache" / "antigravity-toolkit"
MICHELIN_CSV = CACHE_DIR / "michelin_my_maps.csv"
DEFAULT_TASTE_INDEX = Path.home() / ".gemini" / "data" / "food_taste_index.json"
MICHELIN_RAW_URL = (
    "https://raw.githubusercontent.com/ngshiheng/michelin-my-maps/main/data/michelin_my_maps.csv"
)
MICHELIN_MAX_AGE_DAYS = 30
GOSOM_RELEASE_VERSION = "1.30.1"

DAY_MAP = {
    "sun": "Sunday",
    "mon": "Monday",
    "tue": "Tuesday",
    "wed": "Wednesday",
    "thu": "Thursday",
    "fri": "Friday",
    "sat": "Saturday",
}


def find_gosom_binary() -> Path | None:
    found = shutil.which("google-maps-scraper")
    if found:
        return Path(found)
    candidate = Path.home() / ".local" / "bin" / "google-maps-scraper"
    if candidate.is_file() and os.access(candidate, os.X_OK):
        return candidate
    return None


def gosom_install_hint() -> str:
    sys_name = platform.system().lower()
    machine = platform.machine().lower()
    arch = "arm64" if machine in ("arm64", "aarch64") else "amd64"
    os_slug = "darwin" if sys_name == "darwin" else "linux"
    url = (
        f"https://github.com/gosom/google-maps-scraper/releases/download/"
        f"v{GOSOM_RELEASE_VERSION}/google_maps_scraper-{GOSOM_RELEASE_VERSION}-{os_slug}-{arch}"
    )
    return (
        f"mkdir -p ~/.local/bin && curl -fsSL {url} -o ~/.local/bin/google-maps-scraper "
        f"&& chmod +x ~/.local/bin/google-maps-scraper"
    )


def ensure_michelin_csv(force_refresh: bool = False) -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    stale = True
    if MICHELIN_CSV.is_file() and MICHELIN_CSV.stat().st_size > 10_000:
        age = dt.datetime.now().timestamp() - MICHELIN_CSV.stat().st_mtime
        stale = age > (MICHELIN_MAX_AGE_DAYS * 86400)
    if force_refresh or stale:
        tmp = MICHELIN_CSV.with_suffix(".csv.tmp")
        urllib.request.urlretrieve(MICHELIN_RAW_URL, tmp)
        tmp.replace(MICHELIN_CSV)
    return MICHELIN_CSV


def load_michelin_rows(force_refresh: bool = False) -> list[dict[str, Any]]:
    path = ensure_michelin_csv(force_refresh=force_refresh)
    rows: list[dict[str, Any]] = []
    with path.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            try:
                lat = float(r["Latitude"])
                lon = float(r["Longitude"])
            except (KeyError, TypeError, ValueError):
                continue
            rows.append(
                {
                    "name": (r.get("Name") or "").strip(),
                    "address": (r.get("Address") or "").strip(),
                    "location": (r.get("Location") or "").strip(),
                    "price": (r.get("Price") or "").strip(),
                    "cuisine": (r.get("Cuisine") or "").strip(),
                    "lat": lat,
                    "lon": lon,
                    "award": (r.get("Award") or "").strip(),
                    "green_star": str(r.get("GreenStar") or "0").strip() == "1",
                    "michelin_url": (r.get("Url") or "").strip(),
                    "website": (r.get("WebsiteUrl") or "").strip(),
                    "description": (r.get("Description") or "").strip(),
                }
            )
    return rows


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r_earth = 6_371_000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r_earth * math.asin(math.sqrt(a))


def norm_name(text: str) -> str:
    s = (text or "").lower()
    for src, dst in [
        ("á", "a"),
        ("à", "a"),
        ("â", "a"),
        ("ä", "a"),
        ("é", "e"),
        ("è", "e"),
        ("ê", "e"),
        ("í", "i"),
        ("ó", "o"),
        ("ō", "o"),
        ("ú", "u"),
        ("ū", "u"),
        ("ñ", "n"),
    ]:
        s = s.replace(src, dst)
    return re.sub(r"[^a-z0-9]", "", s)


def make_maps_link(title: str, address: str) -> str:
    q = f"{title} {address}".strip()
    return f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote_plus(q)}"


def parse_gosom_ndjson(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    if not path.is_file():
        return records
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(obj, list):
                records.extend(x for x in obj if isinstance(x, dict))
            elif isinstance(obj, dict):
                records.append(obj)
    return records


def run_gosom_sweep(
    binary: Path,
    queries: list[str],
    geos: list[str],
    radius: int,
    depth: int,
    lang: str,
    concurrency: int,
) -> list[dict[str, Any]]:
    dedup: dict[str, dict[str, Any]] = {}
    with tempfile.TemporaryDirectory(prefix="place_scout_") as tmpdir:
        tmp = Path(tmpdir)
        qfile = tmp / "queries.txt"
        qfile.write_text("\n".join(q.strip() for q in queries if q.strip()) + "\n", encoding="utf-8")

        procs: list[tuple[subprocess.Popen[str], Path]] = []
        for idx, geo in enumerate(geos):
            out_file = tmp / f"out_{idx}.json"
            cmd = [
                str(binary),
                "-input",
                str(qfile),
                "-results",
                str(out_file),
                "-json",
                "-fast-mode",
                "-geo",
                geo.strip(),
                "-radius",
                str(radius),
                "-depth",
                str(depth),
                "-lang",
                lang,
                "-c",
                str(concurrency),
                "-exit-on-inactivity",
                "15s",
            ]
            procs.append(
                (
                    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True),
                    out_file,
                )
            )

        for proc, out_file in procs:
            proc.wait()
            for r in parse_gosom_ndjson(out_file):
                lat = r.get("latitude")
                lon = r.get("longitude")
                if lat is None or lon is None:
                    continue
                cid = str(r.get("cid") or f"{r.get('title','')}|{r.get('address','')}")
                prev = dedup.get(cid)
                if prev is None or (r.get("review_count") or 0) > (prev.get("review_count") or 0):
                    dedup[cid] = r
    return list(dedup.values())


def extract_days(open_hours: dict[str, Any] | None, days: list[str]) -> tuple[dict[str, str], list[str]]:
    oh = open_hours or {}
    summary: dict[str, str] = {}
    closed: list[str] = []
    for short in days:
        full = DAY_MAP[short]
        vals = oh.get(full)
        if not vals:
            summary[short.title()] = "?"
        else:
            joined = ", ".join(str(v) for v in vals)
            summary[short.title()] = joined
            if "closed" in joined.lower():
                closed.append(short.title())
    return summary, closed


def match_michelin(place: dict[str, Any], michelin_rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    lat = float(place["latitude"])
    lon = float(place["longitude"])
    pn = norm_name(place.get("title") or "")
    best: tuple[float, dict[str, Any]] | None = None
    for m in michelin_rows:
        # Fast bounding box pre-filter (~0.0025 deg ~ 250m)
        if abs(m["lat"] - lat) > 0.0025 or abs(m["lon"] - lon) > 0.003:
            continue
        dist = haversine_m(lat, lon, m["lat"], m["lon"])
        if dist > 180:
            continue
        mn = norm_name(m["name"])
        name_hit = bool(mn and pn and (mn[:5] in pn or pn[:5] in mn or mn == pn))
        if name_hit:
            if best is None or dist < best[0]:
                best = (dist, m)
    return best[1] if best else None


def load_taste_venues(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
        return [v for v in doc.get("venues", []) if isinstance(v, dict)]
    except (OSError, json.JSONDecodeError):
        return []


def match_taste_venue(place: dict[str, Any], taste_venues: list[dict[str, Any]]) -> dict[str, Any] | None:
    lat = float(place["latitude"])
    lon = float(place["longitude"])
    pn = norm_name(place.get("title") or "")
    best: tuple[float, dict[str, Any]] | None = None
    for v in taste_venues:
        gm = v.get("google_maps") or {}
        vlat, vlon = gm.get("lat"), gm.get("lon")
        if vlat is None or vlon is None:
            continue
        if abs(vlat - lat) > 0.0025 or abs(vlon - lon) > 0.003:
            continue
        dist = haversine_m(lat, lon, float(vlat), float(vlon))
        if dist > 160:
            continue
        cands = [norm_name(v.get("canonical_name") or ""), *(norm_name(r) for r in v.get("raw_names", []))]
        name_hit = any(cn and pn and ((cn in pn or pn in cn) and min(len(cn), len(pn)) >= 4) for cn in cands)
        if name_hit:
            if best is None or dist < best[0]:
                best = (dist, v)
    return best[1] if best else None


def find_nearby_favorite_bars(
    lat: float, lon: float, taste_venues: list[dict[str, Any]], max_radius_m: int
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for v in taste_venues:
        if v.get("venue_type") not in ("cocktail_bar", "rooftop_bar"):
            continue
        gm = v.get("google_maps") or {}
        vlat, vlon = gm.get("lat"), gm.get("lon")
        if vlat is None or vlon is None:
            continue
        dist = haversine_m(lat, lon, float(vlat), float(vlon))
        if 10 < dist <= max_radius_m:
            tier_label = (
                "Tier 1" if "tier_1_cocktail" in v.get("tiers", [])
                else ("Tier 2" if "tier_2_cocktail" in v.get("tiers", [])
                      else ("Rooftop" if "Rooftops" in v.get("categories", []) else "Saved Bar"))
            )
            out.append(
                {
                    "title": v["canonical_name"],
                    "tier": tier_label,
                    "tier_weight": v.get("tier_weight", 1),
                    "distance_m": round(dist),
                    "walk_min": max(1, round(dist / 80.0)),
                    "favorite_drinks": v.get("favorite_items", []),
                    "maps_link": gm.get("maps_link") or make_maps_link(v["canonical_name"], gm.get("address", "")),
                    "closed_on": gm.get("closed_on", []),
                }
            )
    out.sort(key=lambda x: (-x["tier_weight"], x["distance_m"]))
    return out[:3]


def is_drinking_venue(place: dict[str, Any]) -> bool:
    cat = (place.get("category") or "").lower()
    title = (place.get("title") or "").lower()
    bar_terms = ("cocktail", "bar", "lounge", "pub", "speakeasy", "wine", "izakaya", "taproom", "brewery")
    if not any(k in cat for k in bar_terms):
        return False
    if "restaurant" in cat or "sushi" in cat or "omakase" in title:
        return False
    return True


def cmd_doctor(args: argparse.Namespace) -> int:
    binary = find_gosom_binary()
    status: dict[str, Any] = {
        "google_maps_scraper": str(binary) if binary else None,
        "google_maps_scraper_ok": binary is not None,
        "michelin_csv": str(MICHELIN_CSV),
        "michelin_csv_exists": MICHELIN_CSV.is_file(),
    }
    if not binary:
        status["install_hint"] = gosom_install_hint()
    if args.refresh_michelin or not MICHELIN_CSV.is_file():
        ensure_michelin_csv(force_refresh=args.refresh_michelin)
        status["michelin_csv_exists"] = MICHELIN_CSV.is_file()
    if MICHELIN_CSV.is_file():
        age_days = (dt.datetime.now().timestamp() - MICHELIN_CSV.stat().st_mtime) / 86400
        rows = load_michelin_rows(force_refresh=False)
        status["michelin_rows"] = len(rows)
        status["michelin_age_days"] = round(age_days, 1)
        status["michelin_stale"] = age_days > MICHELIN_MAX_AGE_DAYS
    status["taste_index"] = str(DEFAULT_TASTE_INDEX)
    status["taste_index_exists"] = DEFAULT_TASTE_INDEX.is_file()
    if DEFAULT_TASTE_INDEX.is_file():
        t_venues = load_taste_venues(DEFAULT_TASTE_INDEX)
        status["taste_venues_count"] = len(t_venues)
        status["taste_venues_mapped"] = sum(1 for v in t_venues if v.get("google_maps"))
    print(json.dumps(status, indent=2))
    return 0 if binary else 2


def cmd_michelin(args: argparse.Namespace) -> int:
    rows = load_michelin_rows(force_refresh=args.refresh_michelin)
    out = []
    loc_kw = (args.location or "").lower()
    cuisine_kws = [k.strip().lower() for k in (args.cuisine or "").split(",") if k.strip()]
    awards = [a.strip().lower() for a in (args.award or "").split(",") if a.strip()]
    prices = {p.strip() for p in (args.price or "").split(",") if p.strip()}
    addr_kw = (args.address_contains or "").lower()

    for r in rows:
        if loc_kw and loc_kw not in r["location"].lower():
            continue
        if addr_kw and addr_kw not in r["address"].lower():
            continue
        if cuisine_kws and not any(k in r["cuisine"].lower() for k in cuisine_kws):
            continue
        if awards and not any(a in r["award"].lower() for a in awards):
            continue
        if prices and r["price"] not in prices:
            continue
        if args.min_lat is not None and r["lat"] < args.min_lat:
            continue
        if args.max_lat is not None and r["lat"] > args.max_lat:
            continue
        if args.min_lon is not None and r["lon"] < args.min_lon:
            continue
        if args.max_lon is not None and r["lon"] > args.max_lon:
            continue
        out.append({**r, "maps_link": make_maps_link(r["name"], r["address"])})

    award_rank = {"3 Stars": 0, "2 Stars": 1, "1 Star": 2, "Bib Gourmand": 3, "Selected Restaurants": 4}
    out.sort(key=lambda x: (award_rank.get(x["award"], 9), x["name"]))
    print(json.dumps({"total_matched": len(out), "items": out[: args.limit]}, indent=2, ensure_ascii=False))
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    binary = find_gosom_binary()
    if not binary:
        sys.stderr.write(f"google-maps-scraper not found. Install with:\n  {gosom_install_hint()}\n")
        return 2

    queries = [q.strip() for q in args.queries.split(",") if q.strip()]
    geos = [g.strip() for g in args.geo.split(";") if g.strip()]
    days = [d.strip().lower()[:3] for d in args.days.split(",") if d.strip().lower()[:3] in DAY_MAP]
    if not days:
        days = ["sun", "mon", "tue", "wed", "thu", "fri", "sat"]

    michelin_rows: list[dict[str, Any]] = []
    if args.michelin in ("tag", "only"):
        michelin_rows = load_michelin_rows(force_refresh=args.refresh_michelin)

    taste_venues: list[dict[str, Any]] = []
    if not args.no_taste:
        taste_venues = load_taste_venues(Path(args.taste_index))

    raw_places = run_gosom_sweep(
        binary=binary,
        queries=queries,
        geos=geos,
        radius=args.radius,
        depth=args.depth,
        lang=args.lang,
        concurrency=args.concurrency,
    )

    pair_places: list[dict[str, Any]] = []
    if args.pair_queries:
        p_queries = [q.strip() for q in args.pair_queries.split(",") if q.strip()]
        raw_pairs = run_gosom_sweep(
            binary=binary,
            queries=p_queries,
            geos=geos,
            radius=max(args.pair_radius + 400, 900),
            depth=1,
            lang=args.lang,
            concurrency=args.concurrency,
        )
        for p in raw_pairs:
            if args.pair_strict_bars and not is_drinking_venue(p):
                continue
            pr = float(p.get("review_rating") or 0.0)
            pc = int(p.get("review_count") or 0)
            pair_established = pr >= args.pair_min_rating and pc >= args.pair_min_reviews
            pair_new_opening = (
                not args.no_new_openings
                and pr >= max(args.pair_min_rating, args.new_min_rating)
                and pc >= args.new_min_reviews
            )
            if not (pair_established or pair_new_opening):
                continue
            pair_places.append(p)

    addr_filter = (args.address_contains or "").lower()
    cat_exclude = [c.strip().lower() for c in (args.exclude_categories or "").split(",") if c.strip()]
    results: list[dict[str, Any]] = []

    for r in raw_places:
        title = (r.get("title") or "").strip()
        addr = (r.get("address") or "").strip()
        cat = (r.get("category") or "").strip()
        lat = float(r["latitude"])
        lon = float(r["longitude"])
        rating = float(r.get("review_rating") or 0.0)
        reviews = int(r.get("review_count") or 0)

        if addr_filter and addr_filter not in addr.lower():
            continue
        if cat_exclude and any(ex in cat.lower() for ex in cat_exclude):
            continue
        is_established = rating >= args.min_rating and reviews >= args.min_reviews
        is_new_opening = (
            not args.no_new_openings
            and rating >= args.new_min_rating
            and reviews >= args.new_min_reviews
            and reviews < args.min_reviews
        )
        if not (is_established or is_new_opening):
            continue
        if args.min_lat is not None and lat < args.min_lat:
            continue
        if args.max_lat is not None and lat > args.max_lat:
            continue
        if args.min_lon is not None and lon < args.min_lon:
            continue
        if args.max_lon is not None and lon > args.max_lon:
            continue

        hours_summary, closed_days = extract_days(r.get("open_hours"), days)
        if args.require_open_all_days and closed_days:
            continue

        m_match = match_michelin(r, michelin_rows) if michelin_rows else None
        if args.michelin == "only" and m_match is None:
            continue

        t_match = match_taste_venue(r, taste_venues) if taste_venues else None
        if args.exclude_known and t_match is not None:
            continue

        entry: dict[str, Any] = {
            "title": title,
            "category": cat,
            "rating": rating,
            "reviews": reviews,
            "new_opening": is_new_opening,
            "address": addr,
            "lat": round(lat, 6),
            "lon": round(lon, 6),
            "website": (r.get("web_site") or "").strip(),
            "maps_link": make_maps_link(title, addr),
            "hours": hours_summary,
            "closed_on": closed_days,
            "saved_favorite": (
                {
                    "canonical_name": t_match["canonical_name"],
                    "tiers": t_match.get("tiers", []),
                    "categories": t_match.get("categories", []),
                    "tier_weight": t_match.get("tier_weight", 1),
                    "favorite_items": t_match.get("favorite_items", []),
                }
                if t_match
                else None
            ),
            "michelin": (
                {
                    "award": m_match["award"],
                    "price": m_match["price"],
                    "cuisine": m_match["cuisine"],
                    "green_star": m_match["green_star"],
                    "michelin_url": m_match["michelin_url"],
                    "description": m_match["description"],
                }
                if m_match
                else None
            ),
        }

        if pair_places:
            nearby: list[dict[str, Any]] = []
            for b in pair_places:
                bd = haversine_m(lat, lon, float(b["latitude"]), float(b["longitude"]))
                if 10 < bd <= args.pair_radius:
                    bhours, bclosed = extract_days(b.get("open_hours"), days)
                    nearby.append(
                        {
                            "title": (b.get("title") or "").strip(),
                            "category": (b.get("category") or "").strip(),
                            "rating": float(b.get("review_rating") or 0.0),
                            "reviews": int(b.get("review_count") or 0),
                            "distance_m": round(bd),
                            "walk_min": max(1, round(bd / 80.0)),
                            "address": (b.get("address") or "").strip(),
                            "maps_link": make_maps_link(b.get("title") or "", b.get("address") or ""),
                            "hours": bhours,
                            "closed_on": bclosed,
                        }
                    )
            nearby.sort(key=lambda x: (-x["rating"], x["distance_m"]))
            entry["nearby_pairings"] = nearby[:3]

        if args.pair_with_favorites and taste_venues:
            entry["nearby_favorite_bars"] = find_nearby_favorite_bars(lat, lon, taste_venues, args.pair_radius)

        results.append(entry)

    # Sort: optionally prioritize Michelin-tagged spots, then Google rating & review volume
    if args.sort == "michelin":
        award_rank = {"3 Stars": 0, "2 Stars": 1, "1 Star": 2, "Bib Gourmand": 3, "Selected Restaurants": 4}
        results.sort(
            key=lambda x: (
                award_rank.get(x["michelin"]["award"], 9) if x["michelin"] else 10,
                -x["rating"],
                -x["reviews"],
            )
        )
    elif args.sort == "reviews":
        results.sort(key=lambda x: (-x["reviews"], -x["rating"]))
    else:
        results.sort(key=lambda x: (-x["rating"], -x["reviews"]))

    trimmed = results[: args.limit]
    if args.format == "markdown":
        print(f"| Place | Category | Michelin | Saved | Google | Closed ({','.join(d.title() for d in days)}) | Nearby Pairing |")
        print("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
        for x in trimmed:
            m_txt = f"**{x['michelin']['award']}** (`{x['michelin']['price']}`)" if x["michelin"] else "—"
            sv = x.get("saved_favorite")
            sv_txt = f"★ {', '.join(sv['categories'][:2])}" if sv else "New"
            cl_txt = ", ".join(x["closed_on"]) if x["closed_on"] else "Open all"
            pair_parts: list[str] = []
            if x.get("nearby_favorite_bars"):
                fb = x["nearby_favorite_bars"][0]
                d_preview = ", ".join(d["name"] for d in fb["favorite_drinks"][:2])
                d_str = f" — *{d_preview}*" if d_preview else ""
                pair_parts.append(f"★ **{fb['tier']}** [{fb['title']}]({fb['maps_link']}) ({fb['walk_min']}m{d_str})")
            if x.get("nearby_pairings"):
                top_p = x["nearby_pairings"][0]
                pcl = f" *(closed {','.join(top_p['closed_on'])})*" if top_p["closed_on"] else ""
                pair_parts.append(f"[{top_p['title']}]({top_p['maps_link']}) (★{top_p['rating']}, {top_p['walk_min']}m{pcl})")
            pair_txt = " · ".join(pair_parts) if pair_parts else "—"
            new_badge = " *(New)*" if x.get("new_opening") else ""
            print(
                f"| [{x['title']}]({x['maps_link']}){new_badge} | {x['category']} | {m_txt} | {sv_txt} | "
                f"★{x['rating']} ({x['reviews']:,}) | {cl_txt} | {pair_txt} |"
            )
    else:
        print(
            json.dumps(
                {
                    "scraped_unique": len(raw_places),
                    "matched_after_filters": len(results),
                    "michelin_mode": args.michelin,
                    "items": trimmed,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Google Maps Scraper + optional Michelin CSV tagger")
    sub = p.add_subparsers(dest="command", required=True)

    d = sub.add_parser("doctor", help="Check google-maps-scraper binary and Michelin CSV freshness")
    d.add_argument("--refresh-michelin", action="store_true", help="Force re-download of Michelin CSV")
    d.set_defaults(func=cmd_doctor)

    m = sub.add_parser("michelin", help="Query the offline global Michelin Guide CSV directly")
    m.add_argument("--location", help="Substring filter on Location (e.g. 'New York', 'Bangkok', 'Tokyo')")
    m.add_argument("--address-contains", help="Substring filter on Address")
    m.add_argument("--cuisine", help="Comma-separated cuisine keywords (e.g. 'korean,thai,japanese')")
    m.add_argument("--award", help="Comma-separated awards (e.g. '1 Star,Bib Gourmand,Selected')")
    m.add_argument("--price", help="Comma-separated price tiers (e.g. '$$,$$$')")
    m.add_argument("--min-lat", type=float)
    m.add_argument("--max-lat", type=float)
    m.add_argument("--min-lon", type=float)
    m.add_argument("--max-lon", type=float)
    m.add_argument("--limit", type=int, default=30)
    m.add_argument("--refresh-michelin", action="store_true")
    m.set_defaults(func=cmd_michelin)

    s = sub.add_parser("search", help="Run gosom Fast Mode sweep + optional Michelin tagging + nearby pairings")
    s.add_argument("--queries", required=True, help="Comma-separated CATEGORY queries (e.g. 'thai restaurant,korean restaurant' or 'coffee shop,bakery')")
    s.add_argument("--geo", required=True, help="Semicolon-separated 'lat,lon' centers (e.g. '40.729,-73.986;40.742,-73.989')")
    s.add_argument("--radius", type=int, default=1500, help="Search radius in meters (default: 1500)")
    s.add_argument("--depth", type=int, default=1, help="Result batches per query (1-10, default: 1)")
    s.add_argument("--lang", default="en", help="Google Maps language code (default: en)")
    s.add_argument("--concurrency", type=int, default=4, help="Parallel workers per sweep (default: 4)")
    s.add_argument("--michelin", choices=("tag", "only", "off"), default="tag", help="tag=label Michelin while keeping non-Michelin; only=Michelin matches only; off=skip Michelin completely")
    s.add_argument("--refresh-michelin", action="store_true")
    s.add_argument("--min-rating", type=float, default=4.3)
    s.add_argument("--min-reviews", type=int, default=50)
    s.add_argument("--new-min-rating", type=float, default=4.5, help="Min rating for recent/low-review openings (default: 4.5)")
    s.add_argument("--new-min-reviews", type=int, default=15, help="Min reviews for recent/low-review openings (default: 15)")
    s.add_argument("--no-new-openings", action="store_true", help="Disable automatic inclusion of high-rated low-review new openings")
    s.add_argument("--address-contains", help="Keep only addresses containing this substring (e.g. 'New York, NY 100')")
    s.add_argument("--exclude-categories", help="Comma-separated category substrings to drop")
    s.add_argument("--min-lat", type=float)
    s.add_argument("--max-lat", type=float)
    s.add_argument("--min-lon", type=float)
    s.add_argument("--max-lon", type=float)
    s.add_argument("--days", default="sun,mon,tue,wed,thu,fri,sat", help="Comma-separated days to inspect hours/closures")
    s.add_argument("--require-open-all-days", action="store_true", help="Drop places closed on any listed --days")
    s.add_argument("--pair-queries", help="Optional comma-separated walkable pairing queries (e.g. 'cocktail bar,speakeasy bar,wine bar')")
    s.add_argument("--pair-radius", type=int, default=500, help="Max walking distance in meters for pairings (default: 500)")
    s.add_argument("--pair-min-rating", type=float, default=4.5)
    s.add_argument("--pair-min-reviews", type=int, default=100)
    s.add_argument("--pair-strict-bars", action="store_true", help="Filter pairings strictly to drinking venues (excludes pure restaurants)")
    s.add_argument("--taste-index", default=str(DEFAULT_TASTE_INDEX), help="Path to local personal taste index JSON")
    s.add_argument("--no-taste", action="store_true", help="Disable personal taste index tagging")
    s.add_argument("--exclude-known", action="store_true", help="Hide places already present in the personal taste index")
    s.add_argument("--pair-with-favorites", action="store_true", help="Also surface nearby saved Tier 1/2/rooftop bars with favorite drink notes")
    s.add_argument("--sort", choices=("rating", "reviews", "michelin"), default="rating")
    s.add_argument("--format", choices=("json", "markdown"), default="json")
    s.add_argument("--limit", type=int, default=20)
    s.set_defaults(func=cmd_search)
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
