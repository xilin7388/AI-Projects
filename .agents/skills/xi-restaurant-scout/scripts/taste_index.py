#!/usr/bin/env python3
"""Generic Apple Notes -> Google Maps + Michelin Taste Profile Indexer.

Keeps all personal data strictly inside ~/.gemini/data/food_taste_index.json
(never inside the Git repo). Parses a structured Apple Note with Tier 1 / Tier 2
cocktail bars (with per-bar favorite drinks & optional scores) and categorized
restaurants/cafes/rooftops, resolves every venue against Michelin CSV + local
gosom/google-maps-scraper Fast Mode sweeps, and supports incremental syncing.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

# Allow importing shared helpers from sibling place_scout.py
sys.path.insert(0, str(Path(__file__).resolve().parent))
import place_scout as ps  # noqa: E402

DATA_DIR = Path.home() / ".gemini" / "data"
DEFAULT_INDEX_PATH = DATA_DIR / "food_taste_index.json"
DEFAULT_ALIASES_PATH = DATA_DIR / "taste_aliases.json"

DEFAULT_SWEEP_GEOS = [
    "40.7205,-73.9940",  # SoHo / LES / Chinatown / Tribeca
    "40.7295,-73.9860",  # East Village / Alphabet City
    "40.7345,-74.0035",  # West Village / Meatpacking
    "40.7425,-73.9890",  # Flatiron / NoMad / Gramercy / K-Town
    "40.7575,-73.9850",  # Midtown / Times Sq / Hell's Kitchen
    "40.7685,-73.9660",  # Midtown East / UES / Central Park South
    "40.7175,-73.9570",  # Williamsburg / Greenpoint
    "40.7460,-73.9470",  # Long Island City
]

DEFAULT_SWEEP_QUERIES = [
    "cocktail bar",
    "speakeasy bar",
    "rooftop bar",
    "korean restaurant",
    "japanese restaurant",
    "yakitori sushi ramen",
    "chinese restaurant",
    "thai restaurant",
    "italian restaurant",
    "pizza",
    "steakhouse",
    "mediterranean restaurant",
    "vietnamese restaurant",
    "seafood restaurant",
    "mexican tacos",
    "ice cream gelato",
    "bakery pastry dessert",
    "brunch restaurant",
    "afternoon tea room",
    "coffee shop cafe",
]

SECTION_VENUE_TYPE = {
    "tier_1_cocktail": "cocktail_bar",
    "tier_2_cocktail": "cocktail_bar",
    "other_cocktail": "cocktail_bar",
    "rooftops": "rooftop_bar",
    "ice cream/gelato": "gelato_ice_cream",
    "dessert/pastry": "dessert_pastry",
    "brunch": "brunch",
    "tea": "tea_room",
    "coffee": "coffee_shop",
}


def now_iso() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def read_apple_note(account: str, folder: str, title: str) -> dict[str, str]:
    """Read an Apple Note via macOS osascript (returns title, mod_date, plaintext)."""
    script = f'''
tell application "Notes"
  tell account "{account}"
    tell folder "{folder}"
      repeat with n in notes
        if (name of n as string) is "{title}" then
          set md to (modification date of n as string)
          set pt to (plaintext of n as string)
          return md & "<<<SPLIT>>>" & pt
        end if
      end repeat
    end tell
  end tell
end tell
error "Note not found"
'''
    proc = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Failed reading Apple Note '{title}': {proc.stderr.strip()}")
    raw = proc.stdout
    if "<<<SPLIT>>>" not in raw:
        raise RuntimeError("Unexpected AppleScript output format")
    mod_date, plaintext = raw.split("<<<SPLIT>>>", 1)
    return {
        "account": account,
        "folder": folder,
        "title": title,
        "modification_date": mod_date.strip(),
        "plaintext": plaintext.strip(),
        "sha256": hashlib.sha256(plaintext.strip().encode("utf-8")).hexdigest(),
    }


def load_aliases(path: Path) -> dict[str, Any]:
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"rename": {}, "split": {}}


def parse_drink_list(raw_drinks: str) -> list[dict[str, Any]]:
    """Parse 'Front Room: A, B; Backroom: C (9/10), D' into structured drink items."""
    drinks: list[dict[str, Any]] = []
    segments = [s.strip() for s in raw_drinks.split(";") if s.strip()]
    for seg in segments:
        room = None
        body = seg
        if ":" in seg:
            maybe_room, rest = seg.split(":", 1)
            if len(maybe_room.strip()) <= 25:
                room = maybe_room.strip()
                body = rest.strip()
        for piece in body.split(","):
            piece = piece.strip()
            if not piece:
                continue
            score = None
            m = re.search(r"\((\d+(?:\.\d+)?\s*/\s*10)\)", piece)
            if m:
                score = m.group(1).replace(" ", "")
                piece = (piece[: m.start()] + piece[m.end() :]).strip()
            if piece:
                item: dict[str, Any] = {"name": piece}
                if room:
                    item["room"] = room
                if score:
                    item["score"] = score
                drinks.append(item)
    return drinks


def canonicalize_entries(raw_name: str, aliases: dict[str, Any]) -> list[str]:
    cleaned = raw_name.strip()
    splits = aliases.get("split", {})
    if cleaned in splits:
        return list(splits[cleaned])
    renames = aliases.get("rename", {})
    for k, v in renames.items():
        if cleaned.lower() == k.lower():
            return [v]
    return [cleaned]


def parse_food_note(plaintext: str, aliases: dict[str, Any]) -> list[dict[str, Any]]:
    """Parse Tier 1, Tier 2, Other cocktail bars, and Categories into deduplicated venues."""
    lines = [ln.strip() for ln in plaintext.splitlines() if ln.strip()]
    mode = "header"
    by_key: dict[str, dict[str, Any]] = {}

    def upsert(
        raw_name: str,
        category: str,
        tier: str | None = None,
        weight: int = 1,
        drinks: list[dict[str, Any]] | None = None,
    ) -> None:
        for canon in canonicalize_entries(raw_name, aliases):
            key = ps.norm_name(canon)
            if not key:
                continue
            rec = by_key.get(key)
            if rec is None:
                rec = {
                    "id": key,
                    "canonical_name": canon,
                    "raw_names": [],
                    "tiers": [],
                    "categories": [],
                    "tier_weight": weight,
                    "favorite_items": [],
                    "venue_type": SECTION_VENUE_TYPE.get(
                        (tier or category).lower(), "restaurant"
                    ),
                }
                by_key[key] = rec
            if raw_name not in rec["raw_names"]:
                rec["raw_names"].append(raw_name)
            if tier and tier not in rec["tiers"]:
                rec["tiers"].append(tier)
            if category and category not in rec["categories"]:
                rec["categories"].append(category)
            rec["tier_weight"] = max(rec["tier_weight"], weight)
            if drinks:
                existing_names = {(d["name"].lower(), d.get("room")) for d in rec["favorite_items"]}
                for d in drinks:
                    sig = (d["name"].lower(), d.get("room"))
                    if sig not in existing_names:
                        rec["favorite_items"].append(d)
                        existing_names.add(sig)
            # Keep cocktail_bar if it's Tier 1/2, or rooftop if listed under Rooftops
            if "tier_1_cocktail" in rec["tiers"] or "tier_2_cocktail" in rec["tiers"] or "other_cocktail" in rec["tiers"]:
                rec["venue_type"] = "cocktail_bar"

    for ln in lines:
        low = ln.lower()
        if low == "tier 1":
            mode = "tier1"
            continue
        if low == "tier 2":
            mode = "tier2"
            continue
        if low == "categories":
            mode = "categories"
            continue
        if mode == "header":
            continue

        if mode in ("tier1", "tier2"):
            if low.startswith("other cocktail bars:"):
                rest = ln.split(":", 1)[1]
                for item in rest.split(","):
                    if item.strip():
                        upsert(item.strip(), "Cocktail Bars", tier="other_cocktail", weight=1)
                continue
            if ":" in ln:
                venue_part, drink_part = ln.split(":", 1)
                drinks = parse_drink_list(drink_part)
                tier_tag = "tier_1_cocktail" if mode == "tier1" else "tier_2_cocktail"
                w = 3 if mode == "tier1" else 2
                upsert(venue_part.strip(), "Cocktail Bars", tier=tier_tag, weight=w, drinks=drinks)
            else:
                tier_tag = "tier_1_cocktail" if mode == "tier1" else "tier_2_cocktail"
                upsert(ln, "Cocktail Bars", tier=tier_tag, weight=3 if mode == "tier1" else 2)
        elif mode == "categories":
            if ":" not in ln:
                continue
            cat_name, items_part = ln.split(":", 1)
            cat_clean = cat_name.strip()
            w = 3 if cat_clean.lower() == "favorite restaurants" else (2 if cat_clean.lower() == "michelin" else 1)
            for item in items_part.split(","):
                if item.strip():
                    upsert(item.strip(), cat_clean, weight=w)

    venues = list(by_key.values())
    venues.sort(key=lambda x: (-x["tier_weight"], x["canonical_name"].lower()))
    return venues


def fuzzy_name_score(target: str, candidate: str) -> float:
    """Return 0..1 similarity score using word-boundary awareness to avoid substring collisions."""
    tn = ps.norm_name(target)
    cn = ps.norm_name(candidate)
    if not tn or not cn:
        return 0.0
    if tn == cn:
        return 1.0
    stop = {"the", "nyc", "new", "york", "bar", "restaurant", "cafe", "rooftop", "by", "at", "and", "of", "house"}
    t_toks = [t for t in re.findall(r"[a-z0-9]+", target.lower()) if len(t) >= 2 and t not in stop]
    c_toks = [t for t in re.findall(r"[a-z0-9]+", candidate.lower()) if len(t) >= 2 and t not in stop]
    t_set, c_set = set(t_toks), set(c_toks)
    # Require length ratio >= 0.60 OR whole-word prefix match before substring matching
    if tn in cn or cn in tn:
        shorter = min(len(tn), len(cn))
        longer = max(len(tn), len(cn))
        ratio = shorter / longer
        word_boundary = bool(t_set and c_set and (t_set.issubset(c_set) or c_set.issubset(t_set)))
        if (shorter >= 5 and ratio >= 0.60) or word_boundary:
            return 0.85 + 0.14 * ratio
    if not t_set or not c_set:
        return 0.0
    inter = t_set & c_set
    if not inter:
        return 0.0
    # Reject partial overlap if target has multi-word distinct name and only 1 weak token matches
    recall = len(inter) / len(t_set)
    prec = len(inter) / len(c_set)
    if recall < 0.65:
        return 0.0
    return 0.82 * (0.7 * recall + 0.3 * prec)


def infer_nyc_neighborhood(address: str, lat: float | None, lon: float | None) -> str:
    if lat is None or lon is None:
        return ""
    low = (address or "").lower()
    if "brooklyn" in low:
        return "Williamsburg / Brooklyn" if lat > 40.70 else "Brooklyn"
    if "long island city" in low or "11101" in low or "astoria" in low:
        return "Long Island City / Queens"
    if "queens" in low:
        return "Queens"
    if lat >= 40.768:
        return "Upper East Side" if lon > -73.972 else "Upper West Side"
    if lat >= 40.752:
        if lon < -73.987:
            return "Hell's Kitchen / Midtown West"
        return "Midtown" if lon < -73.975 else "Midtown East"
    if lat >= 40.745:
        return "Koreatown / NoMad" if lon < -73.983 else "Murray Hill / Midtown South"
    if lat >= 40.736:
        if lon < -73.998:
            return "Chelsea / Meatpacking"
        return "Flatiron / Gramercy"
    if lat >= 40.7255:
        if lon < -73.997:
            return "West Village"
        return "East Village / NoHo"
    if lat >= 40.715:
        return "SoHo / Nolita" if lon < -73.994 else "Lower East Side"
    return "Chinatown / Tribeca / FiDi"


def resolve_venues(
    venues: list[dict[str, Any]],
    existing_by_id: dict[str, dict[str, Any]],
    force_rescrape: bool = False,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    michelin_rows = [
        r for r in ps.load_michelin_rows(force_refresh=False)
        if any(loc in r["location"] for loc in ("New York", "Brooklyn", "Queens", "Bronx"))
    ]

    # Reuse already-resolved venues unless force_rescrape
    to_resolve = []
    for v in venues:
        prev = existing_by_id.get(v["id"])
        if prev and prev.get("google_maps") and not force_rescrape:
            v["google_maps"] = prev["google_maps"]
            v["michelin"] = prev.get("michelin")
            if prev.get("traits"):
                v["traits"] = prev["traits"]
        else:
            to_resolve.append(v)

    scraped_pool: list[dict[str, Any]] = []
    binary = ps.find_gosom_binary()
    if to_resolve and binary:
        scraped_pool = ps.run_gosom_sweep(
            binary=binary,
            queries=DEFAULT_SWEEP_QUERIES,
            geos=DEFAULT_SWEEP_GEOS,
            radius=1400,
            depth=2,
            lang="en",
            concurrency=4,
        )
        # Keep NYC metro only
        scraped_pool = [
            r for r in scraped_pool
            if r.get("latitude") and 40.64 <= float(r["latitude"]) <= 40.85 and -74.05 <= float(r["longitude"]) <= -73.80
        ]

    resolved_gmaps = 0
    resolved_michelin_only = 0
    unresolved: list[str] = []

    for v in to_resolve:
        names_to_try = [v["canonical_name"], *v["raw_names"]]

        # 1. Michelin match
        best_m: tuple[float, dict[str, Any]] | None = None
        for m in michelin_rows:
            sc = max(fuzzy_name_score(n, m["name"]) for n in names_to_try)
            if sc >= 0.80 and (best_m is None or sc > best_m[0]):
                best_m = (sc, m)
        if best_m:
            m = best_m[1]
            v["michelin"] = {
                "award": m["award"],
                "price": m["price"],
                "cuisine": m["cuisine"],
                "green_star": m["green_star"],
                "michelin_url": m["michelin_url"],
                "description": m["description"],
            }
        else:
            v["michelin"] = None

        # 2. Google Maps gosom pool match
        best_g: tuple[float, dict[str, Any]] | None = None
        for r in scraped_pool:
            title = r.get("title") or ""
            sc = max(fuzzy_name_score(n, title) for n in names_to_try)
            # Proximity boost if Michelin already gave exact coordinates
            if best_m and r.get("latitude") and r.get("longitude"):
                dist = ps.haversine_m(best_m[1]["lat"], best_m[1]["lon"], float(r["latitude"]), float(r["longitude"]))
                if dist < 120 and sc >= 0.55:
                    sc = min(1.0, sc + 0.30)
            if sc >= 0.78:
                # Tie-break by higher review count
                if best_g is None or sc > best_g[0] + 0.01 or (
                    abs(sc - best_g[0]) <= 0.01 and (r.get("review_count") or 0) > (best_g[1].get("review_count") or 0)
                ):
                    best_g = (sc, r)

        if best_g:
            r = best_g[1]
            lat = float(r["latitude"])
            lon = float(r["longitude"])
            addr = (r.get("address") or "").strip()
            hours_summary, closed_days = ps.extract_days(r.get("open_hours"), ["sun", "mon", "tue", "wed", "thu", "fri", "sat"])
            v["google_maps"] = {
                "matched_title": (r.get("title") or "").strip(),
                "match_score": round(best_g[0], 2),
                "cid": str(r.get("cid") or ""),
                "category": (r.get("category") or "").strip(),
                "rating": float(r.get("review_rating") or 0.0),
                "reviews": int(r.get("review_count") or 0),
                "address": addr,
                "neighborhood": infer_nyc_neighborhood(addr, lat, lon),
                "lat": round(lat, 6),
                "lon": round(lon, 6),
                "website": (r.get("web_site") or "").strip(),
                "maps_link": ps.make_maps_link(r.get("title") or v["canonical_name"], addr),
                "hours": hours_summary,
                "closed_on": closed_days,
                "source": "gosom_fast_mode",
            }
            resolved_gmaps += 1
        elif best_m:
            m = best_m[1]
            v["google_maps"] = {
                "matched_title": m["name"],
                "match_score": round(best_m[0], 2),
                "cid": "",
                "category": m["cuisine"],
                "rating": None,
                "reviews": None,
                "address": m["address"],
                "neighborhood": infer_nyc_neighborhood(m["address"], m["lat"], m["lon"]),
                "lat": round(m["lat"], 6),
                "lon": round(m["lon"], 6),
                "website": m["website"],
                "maps_link": ps.make_maps_link(m["name"], m["address"]),
                "hours": {},
                "closed_on": [],
                "source": "michelin_csv_coords",
            }
            resolved_michelin_only += 1
        else:
            v["google_maps"] = None
            unresolved.append(v["canonical_name"])

    stats = {
        "total_venues": len(venues),
        "scraped_pool_size": len(scraped_pool),
        "reused_existing": len(venues) - len(to_resolve),
        "newly_resolved_gosom": resolved_gmaps,
        "newly_resolved_michelin_coords": resolved_michelin_only,
        "unresolved_count": len(unresolved),
        "unresolved_names": unresolved,
    }
    return venues, stats


def cmd_status(args: argparse.Namespace) -> int:
    index_path = Path(args.index)
    note = read_apple_note(args.account, args.folder, args.note_title)
    idx = json.loads(index_path.read_text(encoding="utf-8")) if index_path.is_file() else None
    stored_hash = (idx or {}).get("source_meta", {}).get("sha256")
    out = {
        "index_exists": idx is not None,
        "index_path": str(index_path),
        "note_title": note["title"],
        "note_modified": note["modification_date"],
        "last_synced": (idx or {}).get("last_updated"),
        "in_sync": stored_hash == note["sha256"],
        "indexed_venues": len((idx or {}).get("venues", [])),
        "mapped_venues": sum(1 for v in (idx or {}).get("venues", []) if v.get("google_maps")),
    }
    print(json.dumps(out, indent=2))
    return 0


def cmd_sync(args: argparse.Namespace) -> int:
    index_path = Path(args.index)
    aliases = load_aliases(Path(args.aliases))
    note = read_apple_note(args.account, args.folder, args.note_title)

    existing_doc: dict[str, Any] = {}
    if index_path.is_file():
        existing_doc = json.loads(index_path.read_text(encoding="utf-8"))

    if (
        existing_doc
        and existing_doc.get("source_meta", {}).get("sha256") == note["sha256"]
        and not args.force
    ):
        print(json.dumps({"status": "up_to_date", "last_updated": existing_doc.get("last_updated"), "venues": len(existing_doc.get("venues", []))}, indent=2))
        return 0

    existing_by_id = {v["id"]: v for v in existing_doc.get("venues", [])}
    parsed = parse_food_note(note["plaintext"], aliases)
    resolved, stats = resolve_venues(parsed, existing_by_id, force_rescrape=args.force)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    doc = {
        "last_updated": now_iso(),
        "last_change": f"Synced Apple Note '{note['title']}' ({stats['total_venues']} venues; {stats['unresolved_count']} pending fallback).",
        "source_meta": {
            "account": note["account"],
            "folder": note["folder"],
            "title": note["title"],
            "modification_date": note["modification_date"],
            "sha256": note["sha256"],
        },
        "taste_profile_summary": existing_doc.get("taste_profile_summary") or {},
        "venues": resolved,
    }
    index_path.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"status": "synced", "index_path": str(index_path), "stats": stats}, indent=2, ensure_ascii=False))
    return 0


def cmd_profile(args: argparse.Namespace) -> int:
    index_path = Path(args.index)
    if not index_path.is_file():
        sys.stderr.write(f"Taste index not found at {index_path}. Run 'taste_index.py sync' first.\n")
        return 2
    doc = json.loads(index_path.read_text(encoding="utf-8"))
    venues = doc.get("venues", [])
    summary = {
        "last_updated": doc.get("last_updated"),
        "total_venues": len(venues),
        "mapped_venues": sum(1 for v in venues if v.get("google_maps")),
        "michelin_matched": sum(1 for v in venues if v.get("michelin")),
        "tier_1_bars": [
            {"name": v["canonical_name"], "drinks": v["favorite_items"], "neighborhood": (v.get("google_maps") or {}).get("neighborhood")}
            for v in venues if "tier_1_cocktail" in v.get("tiers", [])
        ],
        "tier_2_bars": [
            {"name": v["canonical_name"], "drinks": v["favorite_items"], "neighborhood": (v.get("google_maps") or {}).get("neighborhood")}
            for v in venues if "tier_2_cocktail" in v.get("tiers", [])
        ],
        "taste_profile_summary": doc.get("taste_profile_summary", {}),
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


def cmd_similar(args: argparse.Namespace) -> int:
    """Inspect anchor venue(s) or categories in the Taste Index to guide look-alike searches."""
    index_path = Path(args.index)
    if not index_path.is_file():
        sys.stderr.write(f"Taste index not found at {index_path}. Run 'taste_index.py sync' first.\n")
        return 2
    doc = json.loads(index_path.read_text(encoding="utf-8"))
    venues = doc.get("venues", [])
    q = (args.query or "").strip().lower()
    cat = (args.category or "").strip().lower()
    tag = (args.tag or "").strip().lower()
    matches = []
    for v in venues:
        names = [v["canonical_name"], *v.get("raw_names", [])]
        cats = v.get("categories", [])
        tr = v.get("traits") or {}
        all_tags = tr.get("vibe_tags", []) + tr.get("flavor_drink_tags", []) + tr.get("food_style_tags", [])
        if q and not any(q in n.lower() for n in names):
            continue
        if cat and not any(cat in c.lower() for c in cats):
            continue
        if tag and not any(tag in t.lower() for t in all_tags):
            continue
        matches.append(
            {
                "name": v["canonical_name"],
                "tiers": v.get("tiers", []),
                "categories": cats,
                "favorite_items": v.get("favorite_items", []),
                "neighborhood": (v.get("google_maps") or {}).get("neighborhood"),
                "maps_link": (v.get("google_maps") or {}).get("maps_link"),
                "michelin": (v.get("michelin") or {}).get("award"),
                "traits": tr,
            }
        )
    print(json.dumps({"matched": len(matches), "venues": matches[: args.limit], "taste_dna": doc.get("taste_profile_summary", {})}, indent=2, ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Personal Food Taste Profile Indexer (Apple Notes -> Google Maps + Michelin)")
    p.add_argument("--index", default=str(DEFAULT_INDEX_PATH), help="Path to local taste index JSON")
    p.add_argument("--aliases", default=str(DEFAULT_ALIASES_PATH), help="Optional local alias normalization JSON")
    p.add_argument("--account", default="iCloud")
    p.add_argument("--folder", default="Notes")
    p.add_argument("--note-title", default="🍔 Food")
    sub = p.add_subparsers(dest="command", required=True)

    st = sub.add_parser("status", help="Check if Apple Note changed since last sync")
    st.set_defaults(func=cmd_status)

    sy = sub.add_parser("sync", help="Parse Apple Note and resolve new/unmapped venues")
    sy.add_argument("--force", action="store_true", help="Re-resolve all venues from scratch")
    sy.set_defaults(func=cmd_sync)

    pr = sub.add_parser("profile", help="Print distilled Taste DNA and Tier 1/2 bars")
    pr.set_defaults(func=cmd_profile)

    sm = sub.add_parser("similar", help="Inspect anchor venue traits & Taste DNA for look-alike scouting")
    sm.add_argument("--query", help="Venue name substring (e.g. 'Angel' or 'Kono')")
    sm.add_argument("--category", help="Category substring (e.g. 'Korean', 'Cocktail Bars', 'Rooftops')")
    sm.add_argument("--tag", help="Trait tag substring (e.g. 'japanese-precision', 'clarified')")
    sm.add_argument("--limit", type=int, default=15)
    sm.set_defaults(func=cmd_similar)
    return p


def main() -> int:
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
