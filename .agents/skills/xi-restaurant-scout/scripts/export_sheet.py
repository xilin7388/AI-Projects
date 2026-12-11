#!/usr/bin/env python3
"""Convert google-maps-scraper CSVs (Web UI Job IDs or files) or place_scout.py JSON
into a clean local CSV and a formatted, readable Google Sheet via gsheets/gdrive CLIs.

Zero external dependencies (Python 3 stdlib only). Keeps personal Drive folder IDs
out of code — pass --folder-id at runtime if filing into a specific Drive folder.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import place_scout  # noqa: E402

GMAPS_DATA_DIR = Path.home() / ".cache" / "antigravity-toolkit" / "gmapsdata"
UUID_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DAY_SHORT = {
    "Monday": "Mon",
    "Tuesday": "Tue",
    "Wednesday": "Wed",
    "Thursday": "Thu",
    "Friday": "Fri",
    "Saturday": "Sat",
    "Sunday": "Sun",
}
AWARD_RANK = {
    "3 Stars": 0,
    "2 Stars": 1,
    "1 Star": 2,
    "Bib Gourmand": 3,
    "Selected Restaurants": 4,
}


def clean_ws(text: str) -> str:
    if not text:
        return ""
    s = text.replace("\u202f", " ").replace("\u00a0", " ").replace("\r", " ").replace("\n", " ")
    return re.sub(r"\s+", " ", s).strip()


def resolve_input_path(raw: str) -> Path | None:
    if raw == "-":
        return None
    p = Path(raw).expanduser()
    if p.is_file():
        return p.resolve()
    if UUID_RE.match(raw.strip()):
        candidate = GMAPS_DATA_DIR / f"{raw.strip()}.csv"
        if candidate.is_file():
            return candidate.resolve()
    if not raw.endswith(".csv"):
        candidate = GMAPS_DATA_DIR / f"{raw.strip()}.csv"
        if candidate.is_file():
            return candidate.resolve()
    raise FileNotFoundError(
        f"Input not found: {raw!r} (also checked {GMAPS_DATA_DIR})"
    )


def format_open_hours(raw_hours: Any) -> tuple[str, str]:
    """Return (compact_hours_summary, closed_days_summary)."""
    if not raw_hours:
        return ("", "")
    obj = raw_hours
    if isinstance(raw_hours, str):
        raw_str = raw_hours.strip()
        if not raw_str or raw_str in ("null", "{}", "[]"):
            return ("", "")
        try:
            obj = json.loads(raw_str)
        except json.JSONDecodeError:
            return (clean_ws(raw_str), "")
    if not isinstance(obj, dict) or not obj:
        return ("", "")

    # Normalize day -> cleaned schedule string
    day_sched: list[tuple[str, str]] = []
    closed_days: list[str] = []
    for day in DAY_ORDER:
        val = obj.get(day)
        if val is None:
            # Check short key (from place_scout.py output)
            val = obj.get(DAY_SHORT[day])
        if val is None:
            continue
        if isinstance(val, list):
            joined = clean_ws(", ".join(str(x) for x in val if x))
        else:
            joined = clean_ws(str(val))
        if not joined or joined.lower() == "closed":
            closed_days.append(DAY_SHORT[day])
            day_sched.append((DAY_SHORT[day], "Closed"))
        else:
            day_sched.append((DAY_SHORT[day], joined))

    if not day_sched:
        return ("", "")

    # Group consecutive days with identical hours
    groups: list[tuple[str, str, str]] = []
    for d_short, sched in day_sched:
        if groups and groups[-1][2] == sched:
            groups[-1] = (groups[-1][0], d_short, sched)
        else:
            groups.append((d_short, d_short, sched))

    if len(groups) == 1 and groups[0][0] == "Mon" and groups[0][1] == "Sun":
        summary = f"Daily {groups[0][2]}"
    else:
        parts = []
        for start, end, sched in groups:
            span = start if start == end else f"{start}–{end}"
            parts.append(f"{span} {sched}")
        summary = "; ".join(parts)

    closed_str = ", ".join(closed_days) if closed_days else "Open daily"
    return (summary, closed_str)


NYC_NEIGHBORHOODS: list[tuple[str, float, float]] = [
    # Manhattan
    ("FiDi", 40.7075, -74.0090),
    ("Tribeca", 40.7195, -74.0089),
    ("Chinatown", 40.7158, -73.9970),
    ("LES", 40.7175, -73.9875),
    ("SoHo", 40.7233, -74.0018),
    ("Nolita", 40.7228, -73.9950),
    ("NoHo", 40.7265, -73.9935),
    ("East Village", 40.7275, -73.9845),
    ("West Village", 40.7336, -74.0027),
    ("Greenwich Village", 40.7320, -73.9965),
    ("Union Square", 40.7359, -73.9906),
    ("Gramercy", 40.7375, -73.9845),
    ("Flatiron", 40.7405, -73.9900),
    ("Chelsea", 40.7455, -74.0005),
    ("NoMad", 40.7448, -73.9885),
    ("Koreatown", 40.7478, -73.9872),
    ("Murray Hill", 40.7475, -73.9785),
    ("Hudson Yards", 40.7538, -74.0020),
    ("Bryant Park / Midtown", 40.7536, -73.9835),
    ("Midtown West", 40.7580, -73.9855),
    ("Hell's Kitchen", 40.7610, -73.9930),
    ("Midtown East", 40.7570, -73.9715),
    ("Columbus Circle", 40.7681, -73.9819),
    ("Upper West Side", 40.7850, -73.9750),
    ("Upper East Side", 40.7736, -73.9566),
    ("Harlem", 40.8116, -73.9465),
    # Brooklyn
    ("Williamsburg (Brooklyn)", 40.7128, -73.9575),
    ("Greenpoint (Brooklyn)", 40.7295, -73.9540),
    ("Dumbo (Brooklyn)", 40.7033, -73.9881),
    ("Brooklyn Heights (Brooklyn)", 40.6960, -73.9936),
    ("Cobble Hill (Brooklyn)", 40.6865, -73.9962),
    ("Fort Greene (Brooklyn)", 40.6892, -73.9745),
    ("Park Slope (Brooklyn)", 40.6710, -73.9814),
    ("Bushwick (Brooklyn)", 40.6944, -73.9213),
    # Queens
    ("Long Island City (Queens)", 40.7447, -73.9485),
    ("Astoria (Queens)", 40.7644, -73.9235),
    ("Sunnyside (Queens)", 40.7433, -73.9196),
    ("Jackson Heights (Queens)", 40.7557, -73.8831),
    ("Flushing (Queens)", 40.7654, -73.8318),
]


def resolve_nyc_subneighborhood(lat: float, lon: float) -> str:
    if not (40.49 <= lat <= 40.92 and -74.26 <= lon <= -73.70):
        return ""
    best_name = ""
    best_d2 = 999.0
    for name, nlat, nlon in NYC_NEIGHBORHOODS:
        # Scale lon by cos(40.75°) ≈ 0.757 for Euclidean approximation
        d2 = (lat - nlat) ** 2 + ((lon - nlon) * 0.757) ** 2
        if d2 < best_d2:
            best_d2 = d2
            best_name = name
    return best_name if best_d2 < 0.0025 else ""


def extract_neighborhood(row: dict[str, Any]) -> str:
    explicit = clean_ws(str(row.get("neighborhood") or ""))
    if explicit and explicit.lower() not in ("new york", "ny", "nyc", "manhattan"):
        return explicit
    try:
        lat = float(row.get("lat") or row.get("latitude") or 0.0)
        lon = float(row.get("lon") or row.get("longitude") or 0.0)
    except (TypeError, ValueError):
        lat, lon = 0.0, 0.0
    if lat and lon:
        nyc_sub = resolve_nyc_subneighborhood(lat, lon)
        if nyc_sub:
            return nyc_sub
    comp = row.get("complete_address")
    if isinstance(comp, str) and comp.strip().startswith("{"):
        try:
            obj = json.loads(comp)
            borough = clean_ws(str(obj.get("borough") or ""))
            city = clean_ws(str(obj.get("city") or ""))
            if borough and city and borough.lower() != city.lower():
                return borough
            return borough or city
        except json.JSONDecodeError:
            pass
    addr = clean_ws(str(row.get("address") or ""))
    parts = [p.strip() for p in addr.split(",") if p.strip()]
    if len(parts) >= 3:
        return parts[-2]
    if len(parts) == 2:
        return parts[0]
    return ""


def extract_review_snippet(raw_reviews: Any, max_len: int = 180) -> str:
    """Extract 1-2 short, PII-free review excerpts from Full Mode user_reviews JSON."""
    if not raw_reviews or raw_reviews in ("null", "[]", "{}"):
        return ""
    data = raw_reviews
    if isinstance(raw_reviews, str):
        try:
            data = json.loads(raw_reviews)
        except json.JSONDecodeError:
            return ""
    if not isinstance(data, list):
        return ""
    snippets: list[str] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        desc = clean_ws(str(item.get("Description") or item.get("description") or item.get("text") or ""))
        if len(desc) < 20:
            continue
        if len(desc) > 110:
            desc = desc[:107].rsplit(" ", 1)[0] + "..."
        snippets.append(f'"{desc}"')
        if len(snippets) >= 2:
            break
    joined = " | ".join(snippets)
    if len(joined) > max_len:
        joined = joined[: max_len - 3].rsplit(" ", 1)[0] + "..."
    return joined


def clean_domain(url: str) -> str:
    u = clean_ws(url)
    if not u:
        return ""
    try:
        parsed = urllib.parse.urlparse(u)
        host = (parsed.netloc or "").lower()
        if host.startswith("www."):
            host = host[4:]
        return host or u
    except Exception:
        return u


def normalize_from_csv(path: Path, michelin_mode: str) -> list[dict[str, Any]]:
    michelin_rows = place_scout.load_michelin_rows(force_refresh=False) if michelin_mode != "off" else []
    out: list[dict[str, Any]] = []
    seen: set[str] = set()

    with path.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            title = clean_ws(r.get("title") or r.get("Name") or "")
            if not title:
                continue
            addr = clean_ws(r.get("address") or r.get("Address") or "")
            dedup_key = f"{place_scout.norm_name(title)}|{addr.lower()}"
            if dedup_key in seen:
                continue
            seen.add(dedup_key)

            try:
                rating = round(float(r.get("review_rating") or r.get("rating") or 0.0), 1)
            except ValueError:
                rating = 0.0
            try:
                reviews = int(float(r.get("review_count") or r.get("reviews") or 0))
            except ValueError:
                reviews = 0
            try:
                lat = float(r.get("latitude") or r.get("lat") or 0.0)
                lon = float(r.get("longitude") or r.get("lon") or 0.0)
            except ValueError:
                lat, lon = 0.0, 0.0

            hours_str, closed_str = format_open_hours(r.get("open_hours"))
            website = clean_ws(r.get("website") or r.get("web_site") or r.get("WebsiteUrl") or "")
            price = clean_ws(r.get("price_range") or r.get("Price") or "")
            category = clean_ws(r.get("category") or r.get("Cuisine") or "")
            neighborhood = extract_neighborhood(r)
            snippet = extract_review_snippet(r.get("user_reviews"))

            michelin_badge = ""
            if michelin_rows and lat and lon:
                m = place_scout.match_michelin({"title": title, "latitude": lat, "longitude": lon}, michelin_rows)
                if m:
                    michelin_badge = m["award"]
                    if not price and m.get("price"):
                        price = m["price"]

            avail_str = f"Closed: {closed_str}" if closed_str and closed_str != "Open daily" else (closed_str or "")
            out.append(
                {
                    "place": title,
                    "category": category,
                    "neighborhood": neighborhood,
                    "rating": rating if rating > 0 else "",
                    "reviews": reviews if reviews > 0 else "",
                    "availability": avail_str,
                    "book_url": "",
                    "book_label": "",
                    "hours": hours_str,
                    "address": addr,
                    "maps_url": place_scout.make_maps_link(title, addr),
                    "website": website,
                    "notes": snippet,
                    "michelin": michelin_badge,
                    "saved": "",
                }
            )
    return out


def normalize_from_place_scout_json(payload: dict[str, Any], include_taste: bool) -> list[dict[str, Any]]:
    items = payload.get("items") if isinstance(payload, dict) else payload
    if not isinstance(items, list):
        return []
    out: list[dict[str, Any]] = []
    for x in items:
        if not isinstance(x, dict):
            continue
        title = clean_ws(x.get("title") or x.get("name") or "")
        if not title:
            continue
        addr = clean_ws(x.get("address") or "")
        m = x.get("michelin") or {}
        michelin_badge = clean_ws(m.get("award") or x.get("award") or "") if isinstance(m, dict) else ""
        price = clean_ws((m.get("price") if isinstance(m, dict) else "") or x.get("price") or "")
        hours_str, closed_str = format_open_hours(x.get("hours"))
        if not closed_str and x.get("closed_on"):
            closed_str = ", ".join(str(d) for d in x["closed_on"])
        elif not closed_str and isinstance(x.get("closed_on"), list):
            closed_str = "Open daily"

        notes_parts: list[str] = []
        if include_taste and x.get("nearby_favorite_bars"):
            fb = x["nearby_favorite_bars"][0]
            notes_parts.append(f"Near {fb['tier']}: {fb['title']} ({fb['walk_min']}m)")
        if x.get("nearby_pairings"):
            np = x["nearby_pairings"][0]
            notes_parts.append(f"Nearby: {np['title']} (★{np['rating']}, {np['walk_min']}m)")

        saved_str = ""
        if include_taste and x.get("saved_favorite"):
            sv = x["saved_favorite"]
            saved_str = ", ".join(sv.get("categories", [])[:2]) or "Saved"

        rating_val = x.get("rating")
        reviews_val = x.get("reviews")
        avail_val = clean_ws(str(x.get("availability") or ""))
        if not avail_val:
            avail_val = f"Closed: {closed_str}" if closed_str and closed_str != "Open daily" else (closed_str or "")
        book_url = clean_ws(str(x.get("book_url") or ""))
        book_label = clean_ws(str(x.get("book_label") or ""))
        if not notes_parts and x.get("notes"):
            notes_parts.append(clean_ws(str(x["notes"])))
        out.append(
            {
                "place": title,
                "category": clean_ws(x.get("category") or x.get("cuisine") or ""),
                "neighborhood": extract_neighborhood(x),
                "rating": round(float(rating_val), 1) if rating_val else "",
                "reviews": int(reviews_val) if reviews_val else "",
                "availability": avail_val,
                "book_url": book_url,
                "book_label": book_label,
                "hours": hours_str or clean_ws(str(x.get("hours_str") or "")),
                "address": addr,
                "maps_url": clean_ws(x.get("maps_link") or x.get("maps_url") or place_scout.make_maps_link(title, addr)),
                "website": clean_ws(x.get("website") or ""),
                "notes": " · ".join(notes_parts),
                "michelin": michelin_badge,
                "saved": saved_str,
            }
        )
    return out


def sort_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    def key_fn(r: dict[str, Any]) -> tuple[int, float, int, str]:
        m_rank = AWARD_RANK.get(r["michelin"], 10) if r["michelin"] else 10
        rating = float(r["rating"]) if r["rating"] != "" else 0.0
        reviews = int(r["reviews"]) if r["reviews"] != "" else 0
        return (m_rank, -rating, -reviews, r["place"].lower())

    return sorted(rows, key=key_fn)


def hyperlink_formula(url: str, label: str) -> str:
    if not url:
        return ""
    safe_url = url.replace('"', "%22")
    safe_label = label.replace('"', '""')
    return f'=HYPERLINK("{safe_url}","{safe_label}")'


def run_cli_with_retry(cmd: list[str], retries: int = 3) -> str:
    last_err = ""
    for attempt in range(retries):
        proc = subprocess.run(cmd, capture_output=True, text=True)
        combined = "\n".join(p for p in (proc.stdout.strip(), proc.stderr.strip()) if p)
        if proc.returncode == 0:
            return combined
        last_err = combined
        if ("RATE_LIMIT_EXCEEDED" in combined or "rateLimitExceeded" in combined or "429" in combined) and attempt + 1 < retries:
            time.sleep(12 * (attempt + 1))
            continue
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}\n{last_err}")
    raise RuntimeError(f"Command exhausted retries: {' '.join(cmd)}\n{last_err}")


def parse_created_sheet(output: str) -> tuple[str, str]:
    text = output.strip()
    if text.startswith("{"):
        try:
            obj = json.loads(text)
            sid = obj.get("spreadsheetId") or obj.get("id") or ""
            url = obj.get("spreadsheetUrl") or (f"https://docs.google.com/spreadsheets/d/{sid}/edit" if sid else "")
            if sid:
                return sid, url
        except json.JSONDecodeError:
            pass
    m_url = re.search(r"https://docs\.google\.com/spreadsheets/d/([a-zA-Z0-9_-]+)", text)
    if m_url:
        sid = m_url.group(1)
        return sid, f"https://docs.google.com/spreadsheets/d/{sid}/edit"
    m_id = re.search(r"\bID:\s*([a-zA-Z0-9_-]{20,})\b", text)
    if m_id:
        sid = m_id.group(1)
        return sid, f"https://docs.google.com/spreadsheets/d/{sid}/edit"
    raise RuntimeError(f"Could not parse spreadsheet ID from gsheets create output:\n{text}")


def build_columns(
    rows: list[dict[str, Any]],
    include_taste: bool,
    availability_col: str = "Availability",
) -> list[tuple[str, str]]:
    cols = [
        ("place", "Restaurant"),
        ("neighborhood", "Neighborhood"),
        ("category", "Category"),
        ("rating", "Rating"),
        ("reviews", "Reviews"),
        ("availability", availability_col),
    ]
    if any(r.get("book_url") for r in rows):
        cols.append(("book_url", "Book"))
    if any(r.get("notes") for r in rows):
        cols.append(("notes", "Booking Policy & Notes"))
    cols.extend(
        [
            ("hours", "Hours"),
            ("address", "Address"),
            ("website", "Website"),
        ]
    )
    if include_taste and any(r.get("saved") for r in rows):
        cols.append(("saved", "Saved"))
    # Always include Michelin flag at the very end
    cols.append(("michelin", "Michelin"))
    return cols


def write_clean_csv(path: Path, rows: list[dict[str, Any]], cols: list[tuple[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([label for _, label in cols])
        for r in rows:
            writer.writerow([r.get(key, "") for key, _ in cols])


def infer_book_label(url: str, explicit_label: str = "") -> str:
    if explicit_label:
        return explicit_label
    u = url.lower()
    if "resy.com" in u:
        return "Book on Resy"
    if "opentable.com" in u:
        return "OpenTable"
    if "exploretock.com" in u or "tock" in u:
        return "Book on Tock"
    if "sevenrooms.com" in u:
        return "SevenRooms"
    return "Reserve"


def build_sheet_matrix(rows: list[dict[str, Any]], cols: list[tuple[str, str]]) -> list[list[Any]]:
    matrix: list[list[Any]] = [[label for _, label in cols]]
    for r in rows:
        sheet_row: list[Any] = []
        for key, _ in cols:
            val = r.get(key, "")
            if key == "place":
                maps_url = str(r.get("maps_url") or "")
                sheet_row.append(hyperlink_formula(maps_url, str(val)) if maps_url else val)
            elif key == "book_url" and val:
                sheet_row.append(hyperlink_formula(str(val), infer_book_label(str(val), str(r.get("book_label") or ""))))
            elif key == "website" and val:
                sheet_row.append(hyperlink_formula(str(val), clean_domain(str(val))))
            else:
                sheet_row.append(val)
        matrix.append(sheet_row)
    return matrix


def create_and_format_google_sheet(
    title: str,
    matrix: list[list[Any]],
    cols: list[tuple[str, str]],
    folder_id: str | None,
    spreadsheet_id: str | None = None,
) -> tuple[str, str]:
    if not shutil.which("gsheets"):
        raise RuntimeError("`gsheets` CLI not found on PATH. Ensure the Google Sheets plugin is enabled.")

    # 1. Create spreadsheet (or reuse existing --spreadsheet-id)
    if spreadsheet_id:
        sheet_id = spreadsheet_id
        sheet_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/edit"
    else:
        create_out = run_cli_with_retry(["gsheets", "mutate", "create", "--title", title, "--json"])
        sheet_id, sheet_url = parse_created_sheet(create_out)

    # 2. Rename Sheet1 -> Ranked Picks (ignore if already named Ranked Picks)
    tab_name = "Ranked Picks"
    try:
        run_cli_with_retry(["gsheets", "mutate", "rename-sheet", sheet_id, "--sheet-id", "0", "--title", tab_name])
    except RuntimeError:
        pass

    # 3. Clear & write all rows in a single batch call (evaluates =HYPERLINK formulas & numbers)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
        json.dump(
            [
                {"op": "clear", "range": f"'{tab_name}'!A1:Z200"},
                {"op": "write", "range": f"'{tab_name}'!A1", "data": matrix},
            ],
            tf,
            ensure_ascii=False,
        )
        batch_path = Path(tf.name)
    try:
        run_cli_with_retry(["gsheets", "mutate", "batch", sheet_id, "-f", str(batch_path)])
    finally:
        batch_path.unlink(missing_ok=True)

    nrows = len(matrix)
    ncols = len(cols)

    # 4. Header styling + body wrap + borders + freeze row 1 & col 1
    run_cli_with_retry(
        [
            "gsheets", "mutate", "format", sheet_id,
            "--sheet-id", "0",
            "--start-row", "0", "--end-row", "1",
            "--start-col", "0", "--end-col", str(ncols),
            "--bold", "--align", "CENTER",
            "--bg-color", "#1F2937", "--fg-color", "#FFFFFF", "--wrap",
        ]
    )
    if nrows > 1:
        run_cli_with_retry(
            [
                "gsheets", "mutate", "format", sheet_id,
                "--sheet-id", "0",
                "--start-row", "1", "--end-row", str(nrows),
                "--start-col", "0", "--end-col", str(ncols),
                "--wrap",
            ]
        )
    run_cli_with_retry(["gsheets", "mutate", "freeze", sheet_id, "--sheet-id", "0", "--rows", "1", "--cols", "1"])
    run_cli_with_retry(
        [
            "gsheets", "mutate", "borders", sheet_id,
            "--sheet-id", "0",
            "--start-row", "0", "--end-row", str(nrows),
            "--start-col", "0", "--end-col", str(ncols),
            "--style", "SOLID", "--color", "#D1D5DB",
        ]
    )

    # 5. Clean column widths (autosize first, then cap/tune wide narrative columns)
    run_cli_with_retry(
        ["gsheets", "mutate", "autosize", sheet_id, "--sheet-id", "0", "--start-col", "0", "--end-col", str(ncols)]
    )
    width_overrides = {
        "place": 210,
        "neighborhood": 145,
        "category": 190,
        "rating": 70,
        "reviews": 80,
        "availability": 300,
        "book_url": 120,
        "notes": 270,
        "hours": 230,
        "address": 225,
        "website": 155,
        "michelin": 140,
    }
    for idx, (key, _) in enumerate(cols):
        if key in width_overrides:
            run_cli_with_retry(
                [
                    "gsheets", "mutate", "set-col-width", sheet_id,
                    "--sheet-id", "0",
                    "--start-col", str(idx), "--end-col", str(idx + 1),
                    "--pixels", str(width_overrides[key]),
                ]
            )

    # 6. Optional filter view (non-fatal)
    try:
        run_cli_with_retry(["gsheets", "mutate", "add-filter-view", sheet_id, "All Places", "--sheet-id", "0"])
    except RuntimeError:
        pass

    # 7. Optional Drive folder move
    if folder_id:
        if not shutil.which("gdrive"):
            raise RuntimeError("`gdrive` CLI not found on PATH; cannot move spreadsheet into --folder-id.")
        run_cli_with_retry(["gdrive", "mutate", "mv", sheet_id, folder_id])

    return sheet_id, sheet_url


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert google-maps-scraper CSVs or place_scout.py JSON into a readable Google Sheet."
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Path to raw google-maps-scraper CSV, bare Web UI Job ID (UUID), place_scout.py JSON file, or '-' for stdin",
    )
    parser.add_argument("--title", help="Google Sheet title (default derived from input filename + date)")
    parser.add_argument("--out-csv", help="Path to write the cleaned local CSV (default: <input_stem>_clean.csv)")
    parser.add_argument("--folder-id", help="Optional Google Drive folder ID to move the created sheet into")
    parser.add_argument("--spreadsheet-id", help="Optional existing Google Spreadsheet ID to populate/update in place")
    parser.add_argument(
        "--michelin",
        choices=("tag", "off"),
        default="tag",
        help="For raw CSV inputs, spatially tag against local Michelin CSV (default: tag)",
    )
    parser.add_argument(
        "--include-taste",
        action="store_true",
        help="Include personal Saved/Taste Index columns (omitted by default so sheets stay shareable)",
    )
    parser.add_argument(
        "--availability-col",
        default="Availability",
        help="Header label for the unified availability column (e.g., 'Sun Dec 20 (6p) Availability')",
    )
    parser.add_argument(
        "--preserve-order",
        action="store_true",
        help="Preserve input row order (e.g., agent Taste-DNA ranking) instead of sorting by raw rating",
    )
    parser.add_argument("--dry-run", action="store_true", help="Write cleaned CSV and print preview without calling gsheets/gdrive")
    args = parser.parse_args()

    src_path = resolve_input_path(args.input)
    if src_path is None:
        raw_text = sys.stdin.read()
        rows = normalize_from_place_scout_json(json.loads(raw_text), include_taste=args.include_taste)
        default_stem = f"restaurant_scout_{dt.date.today().isoformat()}"
        clean_csv_path = Path(args.out_csv).expanduser().resolve() if args.out_csv else (GMAPS_DATA_DIR / f"{default_stem}_clean.csv")
    elif src_path.suffix.lower() == ".json":
        payload = json.loads(src_path.read_text(encoding="utf-8"))
        rows = normalize_from_place_scout_json(payload, include_taste=args.include_taste)
        clean_csv_path = Path(args.out_csv).expanduser().resolve() if args.out_csv else src_path.with_name(f"{src_path.stem}_clean.csv")
    else:
        rows = normalize_from_csv(src_path, michelin_mode=args.michelin)
        clean_csv_path = Path(args.out_csv).expanduser().resolve() if args.out_csv else src_path.with_name(f"{src_path.stem}_clean.csv")

    if not rows:
        sys.stderr.write("No valid place rows found in input.\n")
        return 1

    if not args.preserve_order and not any(r.get("book_url") for r in rows):
        rows = sort_rows(rows)
    cols = build_columns(rows, include_taste=args.include_taste, availability_col=args.availability_col)
    write_clean_csv(clean_csv_path, rows, cols)
    matrix = build_sheet_matrix(rows, cols)

    title = args.title or f"Restaurant Scout — {src_path.stem if src_path else dt.date.today().isoformat()} ({dt.date.today().isoformat()})"

    result: dict[str, Any] = {
        "title": title,
        "source_path": str(src_path) if src_path else "stdin",
        "clean_csv_path": str(clean_csv_path),
        "row_count": len(rows),
        "columns": [label for _, label in cols],
        "folder_id": args.folder_id,
        "dry_run": args.dry_run,
    }

    if args.dry_run:
        result["sample_rows"] = matrix[:4]
    else:
        sheet_id, sheet_url = create_and_format_google_sheet(
            title=title,
            matrix=matrix,
            cols=cols,
            folder_id=args.folder_id,
            spreadsheet_id=args.spreadsheet_id,
        )
        result["spreadsheet_id"] = sheet_id
        result["sheet_url"] = sheet_url

    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
