#!/usr/bin/env python3
"""
/xi-travel v2.0 Google Sheet payload builder, writer & zero-rescrape recompute CLI
(standard-library Python 3 only).

Builds the 3-tab workbook structure:
  1. Search Logic & Methodology
  2. Qualifying (sorted by Per Person USD asc, tie-broken by primary drive time)
  3. Full Market Scan (All N)

Subcommands:
  write      Build and optionally write the 3-tab Google Sheet via `gsheets` CLI.
  recompute  Re-evaluate cached trip_enriched.json for a new headcount or filter
             set (zero Airbnb re-scraping) and optionally update/create a Sheet.
"""

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from geo import compute_capacity  # noqa: E402


def sanitize_title(text: str) -> str:
    return (text or "").replace("/", "-").replace("|", "-").strip()


def format_title_cell(title: str, url: str) -> str:
    clean = sanitize_title(title)
    if not url:
        return clean
    safe_url = url.replace('"', '""')
    safe_title = clean.replace('"', '""')
    return f'=HYPERLINK("{safe_url}", "{safe_title}")'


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


def evaluate_qualification(
    listing: dict,
    filters: dict,
    primary_label: str,
    group_size: int,
) -> tuple[bool, list[str]]:
    reasons = []

    if listing.get("qualifies_custom") is False:
        reasons.append(listing.get("fail_reason") or "Failed custom qualification rule")

    max_big_beds = filters.get("max_big_beds")
    min_real_beds = filters.get("min_real_beds")
    max_shared_big_beds = filters.get("max_shared_big_beds")
    allow_sofa_beds = filters.get("allow_sofa_beds", True)
    min_bedrooms = filters.get("min_bedrooms")
    min_bathrooms = filters.get("min_bathrooms")
    max_guests_per_bath = filters.get("max_guests_per_bath")
    min_stretch_guests = filters.get("min_stretch_guests")
    max_per_person = filters.get("max_per_person")
    max_drive_min = filters.get("max_drive_min_primary")

    big_beds = listing.get("big_beds")
    if max_big_beds is not None and big_beds is not None and big_beds > max_big_beds:
        reasons.append(f"Big beds {big_beds} > max {max_big_beds}")

    real_beds = listing.get("real_beds")
    if min_real_beds is not None and real_beds is not None and real_beds < min_real_beds:
        reasons.append(f"Real beds {real_beds} < min {min_real_beds}")

    # Always enforce capacity against group_size when bed inventory is present
    if real_beds is not None and real_beds > 0:
        cap_no_sofa = listing.get("sleeps_comfortable")
        cap_with_sofa = listing.get("sleeps_stretch_max")
        if allow_sofa_beds is False:
            if cap_no_sofa is not None and cap_no_sofa < group_size:
                reasons.append(f"Real-bed capacity {cap_no_sofa} < {group_size} (no sofa beds)")
        else:
            if cap_with_sofa is not None and cap_with_sofa < group_size:
                reasons.append(f"Max capacity {cap_with_sofa} < {group_size}")

    bedrooms = listing.get("bedrooms")
    if min_bedrooms is not None and bedrooms is not None and bedrooms < min_bedrooms:
        reasons.append(f"Bedrooms {bedrooms} < min {min_bedrooms}")

    baths = listing.get("bathrooms")
    if min_bathrooms is not None and baths is not None and float(baths) < float(min_bathrooms):
        reasons.append(f"Baths {baths} < min {min_bathrooms}")

    gpb = listing.get("guests_per_bath")
    if max_guests_per_bath is not None and gpb is not None and float(gpb) > float(max_guests_per_bath):
        reasons.append(f"{gpb:.1f} guests/bath > max {max_guests_per_bath}")

    stretch_max = listing.get("sleeps_stretch_max")
    if min_stretch_guests is not None and stretch_max is not None and stretch_max < min_stretch_guests:
        reasons.append(f"Stretch capacity {stretch_max} < min {min_stretch_guests}")

    per_person = listing.get("per_person_usd")
    if max_per_person is not None and isinstance(per_person, (int, float)) and per_person > max_per_person:
        reasons.append(f"${per_person:,.0f}/person > cap ${max_per_person:,.0f}")

    if max_drive_min is not None and primary_label:
        route = (listing.get("routes") or {}).get(primary_label)
        if route and route.get("minutes") is not None and route["minutes"] > max_drive_min:
            reasons.append(f"{route['minutes']} min to {primary_label} > max {max_drive_min} min")

    return (len(reasons) == 0, reasons)


def format_stretch_cell(item: dict, group_size: int, stretch_group: int) -> str:
    badge = item.get("stretch_badge") or ""
    stretch_max = item.get("sleeps_stretch_max")
    stay_total = item.get("stay_total_usd")
    if not badge:
        return "n/a"
    if (
        isinstance(stretch_max, (int, float))
        and stretch_max > group_size
        and isinstance(stay_total, (int, float))
    ):
        target_n = min(int(stretch_max), stretch_group) if stretch_group > group_size else int(stretch_max)
        est_pp = stay_total / max(1, target_n)
        return f"{badge} · ~${est_pp:,.0f}/pp @ {target_n}*"
    return badge


def build_workbook(data: dict) -> dict:
    trip = data.get("trip", {})
    filters = data.get("filters", {})
    targets = data.get("targets", [])
    listings = data.get("listings", [])
    primary_label = targets[0]["label"] if targets else ""

    group_size = int(trip.get("group_size") or 6)
    stretch_group = int(trip.get("stretch_group_size") or (group_size + 4))
    nights = int(trip.get("nights") or 1)
    max_shared_big = filters.get("max_shared_big_beds")

    target_headers = [
        f"To {t['label']} ({t.get('short_address') or t.get('address', '')})" for t in targets
    ]
    headers = (
        ["Title", "Agent Rating (1–10)", "Location", "Estimated Address (Near Road, Town)"]
        + target_headers
        + [
            "Qualifies",
            f"Stretch Max (Base {group_size} -> {stretch_group})",
            "Baths (G/B)",
            "Big Beds",
            "Sleeps",
            "Stay Total (Incl. Tax)",
            "Per Night (Incl. Tax)",
            f"Per Person (Incl. Tax @ {group_size})",
            "Rating",
            "Cancellation",
            "Bed Breakdown",
            "Notes",
        ]
    )

    enriched_rows = []
    stretch_ready_count = 0
    for item in listings:
        # Ensure capacity & bath metrics are computed even for legacy v1.1 JSONs
        if item.get("bed_breakdown") or item.get("beds_inventory"):
            cap = compute_capacity(
                item,
                base_group=group_size,
                stretch_group=stretch_group,
                max_shared_big_beds=max_shared_big,
            )
            item["beds_inventory"] = cap["beds_inventory"]
            if item.get("big_beds") is None:
                item["big_beds"] = cap["big_beds"]
            item["real_beds"] = cap["real_beds"]
            item["sleeps_solo"] = cap["sleeps_solo"]
            item["sleeps_comfortable"] = cap["sleeps_comfortable"]
            item["sleeps_stretch_max"] = cap["sleeps_stretch_max"]
            item["stretch_badge"] = cap["stretch_badge"]
            if cap.get("bathrooms") is not None:
                item["bathrooms"] = cap["bathrooms"]
            if cap["baths_display"]:
                item["baths_display"] = cap["baths_display"]
                item["guests_per_bath"] = cap["guests_per_bath"]

        stay_total = item.get("stay_total_usd")
        if isinstance(stay_total, (int, float)):
            per_night = round(stay_total / max(1, nights), 2)
            per_person = round(stay_total / max(1, group_size), 2)
        else:
            per_night = item.get("per_night_usd", "n/a")
            per_person = item.get("per_person_usd", "n/a")
        item["per_night_usd"] = per_night
        item["per_person_usd"] = per_person

        if (item.get("sleeps_stretch_max") or 0) > group_size:
            stretch_ready_count += 1

        ok, fail_reasons = evaluate_qualification(item, filters, primary_label, group_size)
        notes = item.get("notes", "")
        open_beds = (item.get("beds_inventory") or {}).get("open_area_beds", 0)
        if open_beds and "open-area" not in notes.lower() and "living" not in notes.lower():
            notes = f"Heads-up: {open_beds} bed(s) in open/living area. {notes}".strip()
        if not ok and fail_reasons:
            fail_str = "Failed: " + "; ".join(fail_reasons)
            notes = f"{fail_str}. {notes}".strip() if notes else fail_str

        routes = item.get("routes") or {}
        primary_min = (routes.get(primary_label) or {}).get("minutes", 9999)
        sort_price = per_person if isinstance(per_person, (int, float)) else 999999

        agent_score = item.get("agent_rating")
        agent_why = item.get("agent_rationale", "")
        if isinstance(agent_score, (int, float)):
            agent_cell = f"{agent_score:.1f}/10 — {agent_why}".strip(" —") if agent_why else f"{agent_score:.1f}/10"
        else:
            agent_cell = str(agent_score) if agent_score else ""

        row = (
            [
                format_title_cell(item.get("title", ""), item.get("url", "")),
                agent_cell,
                item.get("location", ""),
                item.get("estimated_address", ""),
            ]
            + [format_target_cell(routes.get(t["label"])) for t in targets]
            + [
                "YES" if ok else "NO",
                format_stretch_cell(item, group_size, stretch_group),
                item.get("baths_display") or (str(item["bathrooms"]) if item.get("bathrooms") else "n/a"),
                item.get("big_beds", ""),
                item.get("sleeps_practical") or f"{item.get('sleeps_comfortable', '')} real-bed spots",
                stay_total if stay_total is not None else "n/a (price hidden)",
                per_night,
                per_person,
                item.get("rating", "New / Unrated"),
                item.get("cancellation", ""),
                item.get("bed_breakdown", ""),
                notes,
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
            f"{trip.get('area', 'TBD')} · {trip.get('dates', 'TBD')} · Base: {group_size} guests (Stretch tracked up to {stretch_group}) · {nights} nights",
        ],
        [
            "1. Trip Parameters",
            "Filters & Coverage",
            f"Filters: {json.dumps(filters)} · Scanned: {len(listings)} · Qualifying: {len(qualifying)} · Stretch-compatible (>{group_size}): {stretch_ready_count}",
        ],
    ]
    for idx, t in enumerate(targets):
        role = "Primary Target" if idx == 0 else f"Target #{idx + 1}"
        warn = f" · WARNING: {t['warning']}" if t.get("warning") else ""
        meth_rows.append(
            [
                "2. Target Locations",
                f"{role}: {t['label']}",
                f"{t.get('address', '')} ({t['lat']}, {t['lng']}){warn}",
            ]
        )
    meth_rows.extend(
        [
            [
                "3. Sheet Columns & Formatting",
                "Ranking & Pricing",
                f"Qualifying tab sorted by Per Person (USD @ {group_size}) ascending, ties broken by drive time to primary target. Prices reflect exact checkout totals for base headcount.",
            ],
            [
                "3. Sheet Columns & Formatting",
                "Stretch Capacity (* Extra-Guest Fee Note)",
                f"Homes sleeping >{group_size} show stretch capacity and an estimated $/person (*). Airbnb hosts may add extra-guest fees above {group_size} — re-check finalist URLs at exact final headcount before booking.",
            ],
            [
                "4. Location Estimate Logic",
                "Approximate Map Pin -> Multi-Target Routing",
                "Airbnb hides street addresses until booking. One GPS estimate per listing is extracted from Airbnb's map circle, reverse-geocoded via Nominatim, and routed via OSRM to every target with a seasonal road check.",
            ],
        ]
    )
    for idx, q in enumerate(qualifying[:5], start=1):
        it = q["item"]
        pp = it.get("per_person_usd")
        pp_str = f"${pp:,.0f}/person" if isinstance(pp, (int, float)) else str(pp)
        stretch_str = it.get("stretch_badge", "")
        meth_rows.append(
            [
                "5. Key Listing Notes",
                f"Pick #{idx}: {sanitize_title(it.get('title', ''))}",
                f"{pp_str} · {stretch_str} · {it.get('rating', 'New / Unrated')} · {it.get('nearest_target', '')} · {it.get('notes', '')}",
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
            "stretch_compatible_count": stretch_ready_count,
            "target_count": len(targets),
            "group_size": group_size,
            "stretch_group_size": stretch_group,
        },
    }


def write_to_gsheets(
    workbook: dict,
    title: str,
    sheet_id: str | None = None,
    drive_folder_id: str | None = None,
    share_anyone_edit: bool = True,
) -> dict:
    created_new = False
    if not sheet_id:
        cmd = ["gsheets", "mutate", "create", "--title", title, "--json"]
        out = subprocess.check_output(cmd, text=True)
        try:
            created = json.loads(out)
            sheet_id = created.get("spreadsheetId") or created.get("id")
        except Exception:
            m = re.search(r"([a-zA-Z0-9_-]{25,})", out)
            sheet_id = m.group(1) if m else None
        if not sheet_id:
            raise RuntimeError(f"Could not parse spreadsheetId from gsheets create: {out}")
        created_new = True

    # Ensure each target tab exists and build a single atomic batch payload
    batch_ops = []
    results = []
    for tab in workbook["tabs"]:
        tab_name = tab["name"]
        subprocess.run(
            ["gsheets", "mutate", "add-sheet", sheet_id, "--title", tab_name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        rows = tab["rows"]
        batch_ops.append(
            {
                "op": "write",
                "range": f"'{tab_name}'!A1",
                "data": rows,
                "value_input": "USER_ENTERED",
            }
        )
        results.append({"tab": tab_name, "rows": len(rows)})

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
        json.dump(batch_ops, tf, ensure_ascii=False)
        ops_path = tf.name

    try:
        subprocess.check_call(
            [
                "gsheets",
                "mutate",
                "batch",
                sheet_id,
                "-f",
                ops_path,
                "--value-input",
                "USER_ENTERED",
            ]
        )
    finally:
        Path(ops_path).unlink(missing_ok=True)

    # Best-effort cleanup & polish (remove default Sheet1 on new sheets, freeze headers, autosize)
    if created_new:
        subprocess.run(
            ["gsheets", "mutate", "delete-sheet", sheet_id, "Sheet1"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        if drive_folder_id:
            subprocess.run(
                ["gdrive", "mutate", "mv", sheet_id, drive_folder_id],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )

    if share_anyone_edit:
        subprocess.run(
            ["gdrive", "mutate", "share", sheet_id, "--type", "anyone", "--role", "writer"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )

    for tab in workbook["tabs"]:
        tname = tab["name"]
        subprocess.run(
            ["gsheets", "mutate", "freeze", sheet_id, f"'{tname}'!1:1"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        subprocess.run(
            ["gsheets", "mutate", "autosize", sheet_id, tname],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )

    return {
        "spreadsheet_id": sheet_id,
        "url": f"https://docs.google.com/spreadsheets/d/{sheet_id}/edit",
        "drive_folder_id": drive_folder_id,
        "tabs_written": results,
        "summary": workbook["summary"],
    }


def apply_recompute_overrides(data: dict, args: argparse.Namespace) -> dict:
    trip = data.setdefault("trip", {})
    filters = data.setdefault("filters", {})

    if args.group_size is not None:
        trip["group_size"] = args.group_size
        if args.stretch_size is None:
            trip["stretch_group_size"] = args.group_size + 4
    if args.stretch_size is not None:
        trip["stretch_group_size"] = args.stretch_size
    if args.max_shared_big_beds is not None:
        filters["max_shared_big_beds"] = args.max_shared_big_beds
    if args.min_real_beds is not None:
        filters["min_real_beds"] = args.min_real_beds
    if args.no_sofa_beds:
        filters["allow_sofa_beds"] = False
    if args.allow_sofa_beds:
        filters["allow_sofa_beds"] = True
    if args.min_bathrooms is not None:
        filters["min_bathrooms"] = args.min_bathrooms
    if args.max_guests_per_bath is not None:
        filters["max_guests_per_bath"] = args.max_guests_per_bath
    if args.min_stretch_guests is not None:
        filters["min_stretch_guests"] = args.min_stretch_guests
    if args.max_per_person is not None:
        filters["max_per_person"] = args.max_per_person
    if args.max_drive_min is not None:
        filters["max_drive_min_primary"] = args.max_drive_min

    # Clear prior custom failure flags when recomputing under new rules
    for item in data.get("listings", []):
        item.pop("qualifies_custom", None)
        item.pop("fail_reason", None)

    return data


def main() -> int:
    parser = argparse.ArgumentParser(description="/xi-travel v2.0 Google Sheet writer & recompute CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_w = sub.add_parser("write", help="Build and optionally write the 3-tab Google Sheet")
    p_w.add_argument("--input", required=True, help="Path to trip_enriched.json")
    p_w.add_argument("--title", required=True, help="Google Sheet title")
    p_w.add_argument("--sheet-id", default=None, help="Existing spreadsheet ID to update")
    p_w.add_argument("--drive-folder", default=None, help="Optional Google Drive folder ID")
    p_w.add_argument("--dry-run", action="store_true", help="Print workbook JSON without calling gsheets")

    p_r = sub.add_parser(
        "recompute",
        help="Re-evaluate cached trip_enriched.json for a new headcount or filter set (zero re-scrape)",
    )
    p_r.add_argument("--input", required=True, help="Path to cached trip_enriched.json")
    p_r.add_argument("--output", default=None, help="Optional path to save recomputed JSON")
    p_r.add_argument("--group-size", type=int, default=None, help="New base group size (e.g. 8 or 10)")
    p_r.add_argument("--stretch-size", type=int, default=None, help="New stretch target (default base + 4)")
    p_r.add_argument("--max-shared-big-beds", type=int, default=None)
    p_r.add_argument("--min-real-beds", type=int, default=None)
    p_r.add_argument("--no-sofa-beds", action="store_true")
    p_r.add_argument("--allow-sofa-beds", action="store_true")
    p_r.add_argument("--min-bathrooms", type=float, default=None)
    p_r.add_argument("--max-guests-per-bath", type=float, default=None)
    p_r.add_argument("--min-stretch-guests", type=int, default=None)
    p_r.add_argument("--max-per-person", type=float, default=None)
    p_r.add_argument("--max-drive-min", type=int, default=None)
    p_r.add_argument("--title", default=None, help="Google Sheet title (if writing live)")
    p_r.add_argument("--sheet-id", default=None, help="Existing spreadsheet ID to update")
    p_r.add_argument("--drive-folder", default=None, help="Optional Google Drive folder ID")
    p_r.add_argument("--dry-run", action="store_true", help="Print recomputed workbook JSON only")

    args = parser.parse_args()
    data = json.loads(Path(args.input).read_text(encoding="utf-8"))

    if args.cmd == "recompute":
        data = apply_recompute_overrides(data, args)
        if args.output:
            Path(args.output).write_text(
                json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
            )
        workbook = build_workbook(data)
        if args.dry_run or not args.title:
            print(json.dumps(workbook, indent=2, ensure_ascii=False))
            return 0
        res = write_to_gsheets(workbook, args.title, args.sheet_id, args.drive_folder)
        print(json.dumps(res, indent=2))
        return 0

    workbook = build_workbook(data)
    if args.dry_run:
        print(json.dumps(workbook, indent=2, ensure_ascii=False))
        return 0

    res = write_to_gsheets(workbook, args.title, args.sheet_id, args.drive_folder)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
