#!/usr/bin/env python3
"""
Local Guides Resolver & Anti-Hype Divergence Scorer for xi-restaurant-scout.

Resolves any city or country into its weighted local review platforms
(e.g., Wongnai for Thailand, Foody + Riviu for Vietnam, Tabelog for Japan),
MICHELIN Guide coverage, and local-language Google Maps weighting rules.
"""

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "local_guides.json"

COUNTRY_ALIASES = {
    "th": "thailand",
    "thai": "thailand",
    "vn": "vietnam",
    "viet": "vietnam",
    "jp": "japan",
    "jpn": "japan",
    "kr": "south_korea",
    "korea": "south_korea",
    "south korea": "south_korea",
    "tw": "taiwan",
    "cn": "china_hk",
    "china": "china_hk",
    "hk": "china_hk",
    "hong kong": "china_hk",
    "macau": "china_hk",
    "fr": "france",
    "it": "italy",
    "es": "spain",
    "us": "us",
    "usa": "us",
    "united states": "us",
}


def load_registry() -> dict[str, Any]:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def resolve_profile(reg: dict[str, Any], country: str | None, city: str | None) -> tuple[str, dict[str, Any], bool]:
    countries = reg["countries"]

    # 1. Explicit country match
    if country:
        ck = country.strip().lower()
        if ck in countries:
            return ck, countries[ck], False
        if ck in COUNTRY_ALIASES:
            key = COUNTRY_ALIASES[ck]
            return key, countries[key], False
        for key, prof in countries.items():
            if ck == prof["country"].lower() or ck in prof["country"].lower():
                return key, prof, False

    # 2. City lookup across all countries
    if city:
        q = city.strip().lower()
        for key, prof in countries.items():
            for c in prof.get("cities", []):
                if c == q or c in q or q in c:
                    return key, prof, False
        # Also allow city arg to actually contain a country name (e.g. "Bangkok, Thailand")
        for alias, key in COUNTRY_ALIASES.items():
            if alias in q.split() or alias == q:
                return key, countries[key], False
        for key, prof in countries.items():
            if prof["country"].lower() in q:
                return key, prof, False

    # 3. Fallback for any other international destination
    fb = dict(reg["generic_international_fallback"])
    if country:
        fb["country"] = country.strip()
    elif city:
        fb["country"] = f"International ({city.strip()})"
    return "generic_international", fb, True


def cmd_list(_args: argparse.Namespace) -> int:
    reg = load_registry()
    rows = []
    for key, prof in reg["countries"].items():
        top_sources = [f"{s['name']} ({s['weight']}/10)" for s in prof["sources"]]
        rows.append(
            {
                "key": key,
                "country": prof["country"],
                "local_lang": prof["local_lang"],
                "sources": top_sources,
            }
        )
    print(json.dumps({"countries": rows, "fallback_enabled": True}, indent=2, ensure_ascii=False))
    return 0


def cmd_resolve(args: argparse.Namespace) -> int:
    reg = load_registry()
    key, prof, is_fallback = resolve_profile(reg, args.country, args.city)

    # Check availability of any optional local CLI tools (e.g. tabelog-pp-cli)
    enriched_sources = []
    for s in prof["sources"]:
        item = dict(s)
        if item.get("cli_tool"):
            item["cli_installed"] = bool(shutil.which(item["cli_tool"]))
        if args.venue and item.get("search_template"):
            item["ready_query"] = item["search_template"].format(
                venue=args.venue.strip(),
                city=(args.city or prof["country"]).strip(),
            )
        enriched_sources.append(item)

    payload = {
        "matched_key": key,
        "country": prof["country"],
        "is_fallback": is_fallback,
        "is_non_us": key != "us",
        "local_lang": prof["local_lang"],
        "local_lang_name": prof["local_lang_name"],
        "sources": enriched_sources,
        "anti_hype_note": prof.get("anti_hype_note", ""),
        "global_anti_hype_rules": reg["global_anti_hype_rules"],
        "review_audit_workflow_hint": {
            "pass_local_lang": None if key == "us" else prof["local_lang"],
            "rule": "Pass local_lang into review_audit_workflow.py Args for non-US countries to split local-language vs English reviews.",
        },
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


def cmd_check_divergence(args: argparse.Namespace) -> int:
    local_r = args.local_rating
    eng_r = args.english_rating
    share = args.local_share

    gap = round(eng_r - local_r, 2) if (local_r is not None and eng_r is not None) else None
    flags: list[str] = []
    penalty = 0.0

    if share is not None and share < 0.20:
        flags.append(f"Low local-language share ({round(share * 100)}%) — likely tourist-skewed")
        penalty += 0.35
    if gap is not None and gap >= 0.40:
        flags.append(f"Hype divergence: English ({eng_r:.2f}★) exceeds local ({local_r:.2f}★) by +{gap:.2f}★")
        penalty += min(0.60, gap * 0.65)

    # Weighted effective score (local reviews weighted 3x over English reviews)
    if local_r is not None and eng_r is not None:
        base = 0.75 * local_r + 0.25 * eng_r
    elif local_r is not None:
        base = local_r
    else:
        base = eng_r if eng_r is not None else 0.0

    effective = round(max(1.0, base - penalty), 2)

    if gap is not None and gap >= 0.40:
        verdict = "HYPE_DIVERGENCE"
    elif share is not None and share < 0.20:
        verdict = "TOURIST_SKEWED"
    elif (share is not None and share >= 0.50) and (local_r is None or local_r >= 4.1):
        verdict = "LOCAL_FAVORITE"
    else:
        verdict = "BALANCED"

    print(
        json.dumps(
            {
                "verdict": verdict,
                "local_rating": local_r,
                "english_rating": eng_r,
                "english_minus_local": gap,
                "local_share_pct": round(share * 100, 1) if share is not None else None,
                "penalty_applied": round(penalty, 2),
                "local_weighted_score": effective,
                "flags": flags,
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Resolve country-specific local food review guides and anti-hype weighting.")
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List all configured country local-guide profiles").set_defaults(func=cmd_list)

    r = sub.add_parser("resolve", help="Resolve local review guides for a city or country")
    r.add_argument("--country", help="Country name or code (e.g. 'Thailand', 'Vietnam', 'JP')")
    r.add_argument("--city", help="City name (e.g. 'Bangkok', 'Ho Chi Minh City', 'Tokyo')")
    r.add_argument("--venue", help="Optional restaurant name to pre-fill ready_query templates")
    r.set_defaults(func=cmd_resolve)

    c = sub.add_parser("check-divergence", help="Check tourist/English hype divergence vs. local reviews")
    c.add_argument("--local-rating", type=float, help="Local platform or local-language Google avg rating (0-5)")
    c.add_argument("--english-rating", type=float, help="English/tourist Google avg rating (0-5)")
    c.add_argument("--local-share", type=float, help="Fraction of reviews in local language (0.0-1.0)")
    c.set_defaults(func=cmd_check_divergence)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
