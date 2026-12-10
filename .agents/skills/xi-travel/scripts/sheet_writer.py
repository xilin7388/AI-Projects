#!/usr/bin/env python3
"""
/xi-travel Google Sheet payload builder & writer (standard-library Python 3 only).

Builds the 3-tab workbook structure:
  1. Search Logic & Methodology
  2. Qualifying (sorted by Per Person USD asc, tie-broken by primary drive time)
  3. Full Market Scan (All N)

Supports --dry-run (prints JSON payload without touching Google Drive) or
live writing via the installed `gsheets` CLI.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path


def sanitize_title(text: str) -> str:
    return (text or "").replace("/", "-").replace("|", "-").strip()


def format_target_cell(route: dict | None) -> str:
    if not route:
        return "n/a"
    miles = route.get("miles", 0)
    minutes = route.get("minutes", 0)
    direction = route.get("direction", "")
    est_suffix = " (est.)" if route.get("estimated") else ""
    winter_suffix = " · winter route" if route.get("winter_route") else ""
    label = f"{miles:.1f} mi / ~{minutes} min {direction}{est_suffix}{winter_suffix}".strip()
    url = route.get("gmaps_url", "")
    if not url:
        return label
    safe_url = url.replace('"', '""')
    safe_label = label.replace('"', '""')
    return f'=HYPERLINK("{safe_url}", "{safe_label}")'


def evaluate_qualification(listing: dict, filters: dict, primary_label: str) -> tuple[bool, list[str]]:
    reasons = []
    max_big_beds = filters.get("max_big_beds")
    min_bedrooms = filters.get("min_bedrooms")
    max_per_person = filters.get("max_per_person")
    max_drive_min = filters.get("max_drive_min_primary")

    big_beds = listing.get("big_beds")
    if max_big_beds is not None and big_beds is not None and big_beds > max_big_beds:
        reasons.append(f"Big beds {big_beds} > max {max_big_beds}")

    bedrooms = listing.get("bedrooms")
    if min_bedrooms is not None and bedrooms is not None and bedrooms < min_bedrooms:
        reasons.append(f"Bedrooms {bedrooms} < min {min_bedrooms}")

    per_person = listing.get("per_person_usd")
    if max_per_person is not None and isinstance(per_person, (int, float)) and per_person > max_per_person:
        reasons.append(f"${per_person:,.0f}/person > cap ${max_per_person:,.0f}")

    if max_drive_min is not None and primary_label:
        route = (listing.get("routes") or {}).get(primary_label)
        if route and route.get("minutes") is not None and route["minutes"] > max_drive_min:
            reasons.append(f"{route['minutes']} min to {primary_label} > max {max_drive_min} min")

    return (len(reasons) == 0, reasons)


def build_workbook(data: dict) -> dict:
    trip = data.get("trip", {})
    filters = data.get("filters", {})
    targets = data.get("targets", [])
    listings = data.get("listings", [])
    primary_label = targets[0]["label"] if targets else ""

    target_headers = [
        f"To {t['label']} ({t.get('short_address') or t.get('address', '')})" for t in targets
    ]
    headers = (
        ["Title", "Location", "Estimated Address (Near Road, Town)", "Est. GPS"]
        + target_headers
        + [
            "Nearest Target",
            "Qualifies",
            "Big Beds",
            "Sleeps",
            "Stay Total (USD)",
            "Per Night (USD)",
            "Per Person (USD)",
            "Rating",
            "Bed Breakdown",
            "Notes",
            "Link",
        ]
    )

    group_size = int(trip.get("group_size") or 1)
    nights = int(trip.get("nights") or 1)

    enriched_rows = []
    for item in listings:
        stay_total = item.get("stay_total_usd")
        if isinstance(stay_total, (int, float)):
            per_night = round(stay_total / max(1, nights), 2)
            per_person = round(stay_total / max(1, group_size), 2)
        else:
            per_night = item.get("per_night_usd", "n/a")
            per_person = item.get("per_person_usd", "n/a")
        item["per_night_usd"] = per_night
        item["per_person_usd"] = per_person

        ok, fail_reasons = evaluate_qualification(item, filters, primary_label)
        notes = item.get("notes", "")
        if not ok and fail_reasons:
            fail_str = "Failed: " + "; ".join(fail_reasons)
            notes = f"{fail_str}. {notes}".strip() if notes else fail_str

        routes = item.get("routes") or {}
        primary_min = (routes.get(primary_label) or {}).get("minutes", 9999)
        sort_price = per_person if isinstance(per_person, (int, float)) else 999999

        row = (
            [
                sanitize_title(item.get("title", "")),
                item.get("location", ""),
                item.get("estimated_address", ""),
                item.get("est_gps", ""),
            ]
            + [format_target_cell(routes.get(t["label"])) for t in targets]
            + [
                item.get("nearest_target", ""),
                "YES" if ok else "NO",
                item.get("big_beds", ""),
                item.get("sleeps_practical", ""),
                stay_total if stay_total is not None else "n/a (price hidden)",
                per_night,
                per_person,
                item.get("rating", "New / Unrated"),
                item.get("bed_breakdown", ""),
                notes,
                item.get("url", ""),
            ]
        )
        enriched_rows.append(
            {
                "ok": ok,
                "sort_key": (sort_price, primary_min),
                "row": row,
                "item": item,
            }
        )

    qualifying = sorted([r for r in enriched_rows if r["ok"]], key=lambda x: x["sort_key"])
    all_sorted = sorted(enriched_rows, key=lambda x: (0 if x["ok"] else 1, x["sort_key"]))

    # Tab 1: Search Logic & Methodology
    meth_rows = [
        ["Category", "Rule", "Details"],
        [
            "1. Trip Parameters",
            "Dates & Group",
            f"{trip.get('area', 'TBD')} · {trip.get('dates', 'TBD')} · {group_size} guests ({nights} nights)",
        ],
        [
            "1. Trip Parameters",
            "Filters & Coverage",
            f"Filters: {json.dumps(filters)} · Scanned: {len(listings)} listings · Qualifying: {len(qualifying)}",
        ],
    ]
    for idx, t in enumerate(targets):
        role = "Primary Target" if idx == 0 else f"Target #{idx + 1}"
        meth_rows.append(
            [
                "2. Target Locations",
                f"{role}: {t['label']}",
                f"{t.get('address', '')} ({t['lat']}, {t['lng']})",
            ]
        )
    meth_rows.extend(
        [
            [
                "3. Sheet Columns & Formatting",
                "Ranking & Pricing",
                "Qualifying tab sorted by Per Person (USD) ascending, ties broken by drive time to primary target. Prices reflect exact checkout totals.",
            ],
            [
                "4. Location Estimate Logic",
                "Approximate Map Pin → Multi-Target Routing",
                "Airbnb hides street addresses until booking. One GPS estimate per listing is extracted from Airbnb's map circle, reverse-geocoded via Nominatim, and routed via OSRM to every target with a seasonal road check.",
            ],
        ]
    )
    for idx, q in enumerate(qualifying[:5], start=1):
        it = q["item"]
        pp = it.get("per_person_usd")
        pp_str = f"${pp:,.0f}/person" if isinstance(pp, (int, float)) else str(pp)
        meth_rows.append(
            [
                "5. Key Listing Notes",
                f"Pick #{idx}: {sanitize_title(it.get('title', ''))}",
                f"{pp_str} · {it.get('rating', 'New / Unrated')} · {it.get('nearest_target', '')} · {it.get('notes', '')}",
            ]
        )

    full_tab_name = f"Full Market Scan (All {len(listings)})"
    return {
        "tabs": [
            {"name": "Search Logic & Methodology", "rows": meth_rows},
            {"name": "Qualifying", "rows": [headers] + [r["row"] for r in qualifying]},
            {"name": full_tab_name, "rows": [headers] + [r["row"] for r in all_sorted]},
        ],
        "summary": {
            "total_scanned": len(listings),
            "qualifying_count": len(qualifying),
            "target_count": len(targets),
        },
    }


def write_to_gsheets(workbook: dict, title: str, sheet_id: str | None = None) -> dict:
    if not sheet_id:
        cmd = ["gsheets", "mutate", "create", title, "--json"]
        out = subprocess.check_output(cmd, text=True)
        created = json.loads(out)
        sheet_id = created.get("spreadsheetId") or created.get("id")
        if not sheet_id:
            raise RuntimeError(f"Could not parse spreadsheetId from gsheets create: {out}")

    # Populate tabs via gsheets CLI (USER_ENTERED so =HYPERLINK formulas evaluate)
    results = []
    for tab in workbook["tabs"]:
        tab_name = tab["name"]
        # Ensure tab exists (ignore error if already present)
        subprocess.run(
            ["gsheets", "mutate", "add-sheet", sheet_id, tab_name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        payload = json.dumps(tab["rows"])
        cmd = [
            "gsheets",
            "mutate",
            "write",
            sheet_id,
            f"{tab_name}!A1",
            "--values-json",
            payload,
            "--value-input-option",
            "USER_ENTERED",
        ]
        subprocess.check_call(cmd)
        results.append({"tab": tab_name, "rows": len(tab["rows"])})

    return {
        "spreadsheet_id": sheet_id,
        "url": f"https://docs.google.com/spreadsheets/d/{sheet_id}/edit",
        "tabs_written": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="/xi-travel Google Sheet writer")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_w = sub.add_parser("write", help="Build and optionally write the 3-tab Google Sheet")
    p_w.add_argument("--input", required=True, help="Path to trip_enriched.json")
    p_w.add_argument("--title", required=True, help="Google Sheet title")
    p_w.add_argument("--sheet-id", default=None, help="Existing spreadsheet ID to update")
    p_w.add_argument("--dry-run", action="store_true", help="Print workbook JSON without calling gsheets")

    args = parser.parse_args()
    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    workbook = build_workbook(data)

    if args.dry_run:
        print(json.dumps(workbook, indent=2, ensure_ascii=False))
        return 0

    res = write_to_gsheets(workbook, args.title, args.sheet_id)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
