#!/usr/bin/env python3
"""
Taste Index & Michelin Guide matcher for /xi-reservation.

Matches a list of candidate restaurant names against:
  1. Personal Taste Profile Index (~/.gemini/data/food_taste_index.json)
  2. Cached Michelin Guide CSV (~/.cache/antigravity-toolkit/michelin_my_maps.csv)

Returns structured JSON with each venue's Saved status, Michelin award/details,
and the user's distilled dining_dna for Taste Fit scoring. Strictly stdlib-only
and degrades cleanly if either local file is absent (e.g., on Cloud VMs).
"""

import argparse
import csv
import json
import os
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional

DEFAULT_INDEX_PATH = Path.home() / ".gemini" / "data" / "food_taste_index.json"
DEFAULT_MICHELIN_CSV = (
    Path.home() / ".cache" / "antigravity-toolkit" / "michelin_my_maps.csv"
)


def normalize_name(name: str) -> str:
    """Fold diacritics, lowercase, and strip non-alphanumeric characters."""
    if not name:
        return ""
    decomposed = unicodedata.normalize("NFKD", name)
    ascii_str = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", "", ascii_str.lower())


def normalize_tokens(name: str) -> List[str]:
    """Fold diacritics and split into lowercase alphanumeric tokens."""
    if not name:
        return []
    decomposed = unicodedata.normalize("NFKD", name)
    ascii_str = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return [tok for tok in re.split(r"[^a-z0-9]+", ascii_str.lower()) if tok]


def load_taste_index(index_path: Path) -> Optional[Dict[str, Any]]:
    if not index_path.exists():
        return None
    with index_path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def load_michelin_rows(csv_path: Path) -> Optional[List[Dict[str, str]]]:
    if not csv_path.exists():
        return None
    rows: List[Dict[str, str]] = []
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            rows.append(row)
    return rows


def match_taste_venue(
    query: str, venues: List[Dict[str, Any]]
) -> Optional[Dict[str, Any]]:
    q_norm = normalize_name(query)
    if not q_norm:
        return None

    # Pass 1: exact normalized match against id, canonical_name, or raw_names
    for v in venues:
        candidates = [v.get("id", ""), v.get("canonical_name", "")] + list(
            v.get("raw_names") or []
        )
        for cand in candidates:
            if normalize_name(cand) == q_norm:
                return v

    # Pass 2: token-subset match for multi-word names (e.g., "4 Charles" -> "4 Charles Prime Rib")
    q_tokens = set(normalize_tokens(query))
    if len(q_tokens) >= 2:
        best: Optional[Dict[str, Any]] = None
        best_len = 10**9
        for v in venues:
            cand_tokens = set(normalize_tokens(v.get("canonical_name", "")))
            if q_tokens.issubset(cand_tokens) or (
                len(cand_tokens) >= 2 and cand_tokens.issubset(q_tokens)
            ):
                if len(cand_tokens) < best_len:
                    best = v
                    best_len = len(cand_tokens)
        if best is not None:
            return best

    return None


def match_michelin_row(
    query: str, rows: List[Dict[str, str]], city: Optional[str]
) -> Optional[Dict[str, Any]]:
    q_norm = normalize_name(query)
    if not q_norm:
        return None

    city_norm = normalize_name(city) if city else ""
    exact_city_matches: List[Dict[str, str]] = []
    exact_global_matches: List[Dict[str, str]] = []

    for row in rows:
        r_name = row.get("Name", "")
        if normalize_name(r_name) == q_norm:
            loc_blob = normalize_name(
                f"{row.get('Location', '')} {row.get('Address', '')}"
            )
            if city_norm and city_norm in loc_blob:
                exact_city_matches.append(row)
            else:
                exact_global_matches.append(row)

    picked = None
    if exact_city_matches:
        picked = exact_city_matches[0]
    elif exact_global_matches and not city_norm:
        picked = exact_global_matches[0]
    elif exact_global_matches and len(exact_global_matches) == 1:
        # Only return a single global match when city didn't match if unambiguous
        picked = exact_global_matches[0]

    if not picked:
        return None

    return {
        "name": picked.get("Name"),
        "award": picked.get("Award"),
        "green_star": str(picked.get("GreenStar", "0")).strip() in {"1", "true", "True"},
        "price": picked.get("Price"),
        "cuisine": picked.get("Cuisine"),
        "location": picked.get("Location"),
        "address": picked.get("Address"),
        "michelin_url": picked.get("Url"),
        "website_url": picked.get("WebsiteUrl"),
        "description": (picked.get("Description") or "")[:320],
    }


def cmd_match(args: argparse.Namespace) -> int:
    venue_names = [v.strip() for v in args.venues.split(",") if v.strip()]
    if not venue_names:
        print(json.dumps({"error": "No venue names provided."}), file=sys.stderr)
        return 1

    index_path = Path(os.path.expanduser(args.index))
    michelin_path = Path(os.path.expanduser(args.michelin_csv))

    taste_data = load_taste_index(index_path)
    michelin_rows = load_michelin_rows(michelin_path)

    taste_venues = (taste_data or {}).get("venues", [])
    summary = (taste_data or {}).get("taste_profile_summary", {})

    results: List[Dict[str, Any]] = []
    for name in venue_names:
        t_match = match_taste_venue(name, taste_venues) if taste_venues else None
        m_match = (
            match_michelin_row(name, michelin_rows, args.city)
            if michelin_rows
            else None
        )

        # Fallback to michelin block stored inside taste_index if CSV didn't match
        if not m_match and t_match and t_match.get("michelin"):
            tm = t_match["michelin"]
            m_match = {
                "name": t_match.get("canonical_name"),
                "award": tm.get("award"),
                "green_star": bool(tm.get("green_star")),
                "price": tm.get("price"),
                "cuisine": tm.get("cuisine"),
                "michelin_url": tm.get("michelin_url"),
                "description": (tm.get("description") or "")[:320],
            }

        taste_entry = None
        if t_match:
            taste_entry = {
                "canonical_name": t_match.get("canonical_name"),
                "categories": t_match.get("categories") or [],
                "tiers": t_match.get("tiers") or [],
                "tier_weight": t_match.get("tier_weight"),
                "venue_type": t_match.get("venue_type"),
                "favorite_items": t_match.get("favorite_items") or [],
                "neighborhood": t_match.get("neighborhood"),
                "notes": t_match.get("notes"),
            }

        results.append(
            {
                "query": name,
                "saved_in_taste_index": t_match is not None,
                "taste_entry": taste_entry,
                "michelin": m_match,
            }
        )

    output = {
        "city_filter": args.city,
        "taste_index_available": taste_data is not None,
        "taste_index_last_updated": (taste_data or {}).get("last_updated"),
        "michelin_csv_available": michelin_rows is not None,
        "dining_dna": summary.get("dining_dna") if summary else None,
        "venues": results,
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Match candidate restaurants against personal Taste Index and Michelin Guide."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_match = sub.add_parser("match", help="Match comma-separated venue names")
    p_match.add_argument(
        "--venues",
        required=True,
        help="Comma-separated list of restaurant names (e.g. 'GALO,Leitão,Atomix')",
    )
    p_match.add_argument(
        "--city",
        default=None,
        help="Optional city filter for Michelin CSV matching (e.g. 'New York')",
    )
    p_match.add_argument(
        "--index",
        default=str(DEFAULT_INDEX_PATH),
        help="Path to food_taste_index.json",
    )
    p_match.add_argument(
        "--michelin-csv",
        default=str(DEFAULT_MICHELIN_CSV),
        help="Path to michelin_my_maps.csv",
    )
    p_match.set_defaults(func=cmd_match)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
