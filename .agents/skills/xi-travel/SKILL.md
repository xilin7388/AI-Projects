---
name: xi-travel
description: >-
  Researches Airbnb stays for any trip across 1 to N date windows: scans
  available listings via the browser subagent (or pasted Airbnb URLs), extracts
  room-by-room bed inventories, bathrooms/ratios, stretch-capacity compatibility
  (default base + 4 guests so headcount growth requires zero re-scraping), real
  checkout totals, cancellation terms, amenities, and exact ratings, turns
  Airbnb's approximate map circle into one GPS estimate per listing, computes
  winter-checked driving distance, time, and compass direction to 1 to N target
  locations, and writes a formatted 3-tab Google Sheet ranked by price per
  person. Use when the user invokes /xi-travel or asks to find, compare, or map
  Airbnbs near one or more places. Don't use for hotels, Vrbo, flight
  comparisons (use xi-flight-table), or restaurant bookings (use
  xi-reservation).
---

# Airbnb Trip Planning & Multi-Target Stay Research (`/xi-travel` v2.0)

General-purpose **Airbnb stay research** for any destination, **1 to N date windows**, and **1 to N target locations** (ski lodge, wedding venue, beach, transit hub, friend's rental). Computes **one GPS estimate + full bed/bath/stretch-capacity inventory per listing** and reuses it across every target location and headcount pivot, so adding a target, changing filters, or growing the group (e.g., `6 → 10` people) requires **zero re-scraping**.

**Locked v2.0 scope:** Airbnb only · 1 to N date windows · 1 to N target locations · automatic **base + 4 stretch-capacity tracking** · rank qualifying homes by **price per person (cheapest first)** · no scheduled price re-checks.

## Helper Scripts

Resolve paths relative to this `SKILL.md`:
- [`scripts/geo.py`](./scripts/geo.py) — Zero-dependency Python 3 CLI for Nominatim geocoding (with OSRM drivable-road snap sanity checks), reverse-geocoding (rate-limited ≤ 1 req/s, cached), Airbnb coordinate extraction, structured bed/stretch capacity computation, OSRM multi-target driving routes, compass bearings, seasonal road checks, and no-rescrape target additions.
- [`scripts/seasonal_roads.json`](./scripts/seasonal_roads.json) — Extensible database of winter-closed mountain passes/roads (CO, UT, CA/Tahoe, VT) plus road-name heuristics and speed thresholds.
- [`scripts/extract_listing.js`](./scripts/extract_listing.js) — Browser DOM extractor for Airbnb search cards and listing detail pages (overview guests/bedrooms/beds/baths, room-by-room sleeping arrangements, amenities, cancellation, host badges, and approximate GPS).
- [`scripts/sheet_writer.py`](./scripts/sheet_writer.py) — Zero-dependency Python 3 CLI that builds the compact 3-tab Google Sheet (`Search Logic & Methodology`, `Qualifying`, `Full Market Scan (All N)`) with `=HYPERLINK(...)` target cells, writes via `gsheets mutate batch`, optionally moves to a Drive folder, and provides `recompute` for instant zero-rescrape headcount/filter pivots.

---

## Step 0: Gather Trip Inputs (Ask Only for What's Missing)

| Input | Example | Default if Omitted |
| :--- | :--- | :--- |
| **Destination / search area** | `"Steamboat Springs, CO"` or list of towns | Required (if only targets are given, build a bounding box around them + `0.1°`) |
| **Date window(s) (1 to N)** | `Feb 5–10 & Feb 10–14, 2027` (`YYYY-MM-DD`) | Required (multi-window scans deduplicate shared `room_id`s) |
| **Base group size** | `6 adults` | Required |
| **Stretch group size** | `Up to 10` | **`base + 4`** (tracked automatically on every listing) |
| **Target locations (1 to N)** | `Primary: Steamboat Base` · `Downtown` · `Grocery` | At least 1 required; each gets a short label; **first is Primary** |
| **Sleeping rule** | `Singles: 4+ real beds, max 2 queens shared, no sofa` or `Couples` | Ask once (often filters out > 50% of listings) |
| **Bathroom floor** | `≥ 2 baths` or `≤ 3.5 guests/bath` | Optional hard filter (ratio still shown on every row) |
| **Max drive time / budget cap** | `≤ 15 min` · `≤ $450 / person` | Optional hard filters (distances & prices still shown) |
| **Must-haves (Notes highlights)** | `hot tub, free ski shuttle, garage/EV, pets` | Concisely prefixed in `Notes`, not a hard filter unless requested |
| **Season** | Inferred from dates | Winter (`Nov–Apr` in cold/mountain regions) enables `--winter` road check |

---

## Step A: Geocode Every Target Location Once (With Drivable-Road Check)

Run `geo.py geocode` for each target location:

```bash
python3 <skill-dir>/scripts/geo.py geocode \
  --query "Steamboat Square, Steamboat Springs, CO 80487" \
  --label "Steamboat Base (Gondola Sq)"
```

1. **Check for non-drivable warnings:** `geo.py geocode` inspects OSM `osm_class`/`osm_type` and OSRM `road_snap_meters`. If it flags a warning (e.g., an `aerialway`/gondola cable line, peak, or `> 300 m` off a drivable road), re-geocode the nearest drivable drop-off or parking lot before routing.
2. **Show resolved coordinates + Google Maps links back to the user** (1 line per target) before scraping.
3. Save `targets = [{label, address, short_address, lat, lng}]` into the run's JSON state file (e.g., `<scratch>/trip_scan.json`).

---

## Step B: Scan Airbnb (Browser Subagent or Pasted URLs)

### Default: Built-in `browser` Subagent (`Model: "flash"`)
1. Build the search URL at `adults=<base>` (never cap max guests, so larger 6–14 guest homes are naturally captured) using the bounding box around `targets` padded by `±0.1°`:
   ```text
   https://www.airbnb.com/s/<Area>/homes?checkin=YYYY-MM-DD&checkout=YYYY-MM-DD&adults=<base>&search_type=user_map_move&ne_lat=<>&ne_lng=<>&sw_lat=<>&sw_lng=<>
   ```
   *(Optional: add `&min_beds=<N>` when a strict minimum real-bed count is locked to skip small 1–2 bed studios.)*
2. For **multiple date windows**, run parallel `browser` subagents (1 per window) and exclude Airbnb's "Available for similar dates" non-matching cards.
3. Paginate up to 3 pages (or until no new `/rooms/<id>` listings appear), deduplicate by `room_id`, and capture clean date-specific URLs:
   `https://www.airbnb.com/rooms/<id>?check_in=YYYY-MM-DD&check_out=YYYY-MM-DD&adults=<base>`.
4. **Read-only guardrail:** Never click Reserve, message a host, enter payment details, or bypass CAPTCHAs. If Airbnb prompts for login or a bot check, pause and ask the user.

### Fallback: Pasted Airbnb URLs
If the user pastes Airbnb URLs directly, skip search pagination and proceed directly to Step C.

---

## Step C: Extract Comprehensive Listing Details

Open each candidate's date-specific URL (parallel `browser` workers using `scripts/extract_listing.js`; for multi-window overlap, reuse static bed/bath/amenity/GPS fields and only re-read checkout total & cancellation per window):

| Field | Source | Rule |
| :--- | :--- | :--- |
| **Title & Location** | `h1` + location line | Replace `/` or `|` with `-`; plain `Town, State` |
| **Overview Capacity** | `"X guests · Y bedrooms · Z beds · W baths"` | Capture `airbnb_max_guests`, `bedrooms`, `bathrooms` |
| **Bed Breakdown** | `[data-section-id="SLEEPING_ARRANGEMENT_*"]` (click carousel next if truncated) | Room by room, preserving labels (`Bedroom 1`, `Living room`, `Loft`) so `geo.py` distinguishes private beds from open-area & sofa beds |
| **Stretch Capacity** | Computed by `geo.py` (`compute_capacity`) | Tracks `sleeps_solo`, `sleeps_comfortable`, `sleeps_stretch_max` (capped by `airbnb_max_guests`), and `stretch_badge` (`Up to 10 (real beds)` / `Up to 8 (w/ sofa)` / `Max 6`) |
| **Checkout Total (Incl. Taxes)** | Reserve panel **all-in total INCLUDING taxes** (click price breakdown / underlined total to read `subtotal_usd`, `taxes_usd`, and `Total (USD)`) | Always use the **all-in total including taxes** (never pre-tax search-card teasers) to compute `Stay Total (Incl. Tax)`, `Per Night (Incl. Tax)`, `Per Person (Incl. Tax @ base)`, plus `Est. $/Person @ Stretch*`. If Airbnb hides tax until checkout, apply the local lodging tax rate (e.g., ~18.4% in Steamboat Springs) and label `(incl. est. X% tax)` in `Notes`. |
| **Rating & Host Risk** | Exact `X.XX (N)` or `New / Unrated` | Ignore `"Guest favorite"` badges as ratings; note `Superhost` / `<5 reviews` risk in `Notes` |
| **Cancellation** | Reserve panel | Structured column: e.g., `Free until Jan 31 · $0 today` / `Partial until Feb 3` / `Non-refundable` |
| **Highlights (`Notes`)** | `"What this place offers"` + description | Concise prefix covering **Hot Tub/Pool/Sauna** (private vs shared), **Access/Transit** (walkable / ski-in / free shuttle), **Parking** (garage / EV / AWD), and any red flags (open-area beds, strict quiet hours, seasonal hours) |
| **Approx. Coordinates** | Embedded `(lat, lng)` bound strictly to `room_id` | Accept **only** points inside the search bounding box |

---

## Step D: One GPS Estimate per Listing → Route to Every Target

```bash
python3 <skill-dir>/scripts/geo.py enrich \
  --input <scratch>/trip_scan.json \
  --output <scratch>/trip_enriched.json \
  --winter   # omit in non-winter / flat city trips
```

What `geo.py enrich` performs automatically:
1. **Bed Inventory & Stretch Capacity:** Parses `bed_breakdown` into structured counts (`kings`, `queens`, `doubles`, `bunks`, `singles`, `sofas`, `open_area_beds`), computes `stretch_badge` (default `base + 4`), and computes `guests_per_bath`.
2. **Reverse-geocode once per listing:** Nominatim `reverse?zoom=17` (≤ 1 req/s, cached by 3-decimal lat/lng) → `Near <road>, <town>`.
3. **OSRM multi-target routing + winter check:** Miles, rounded minutes, compass direction (`N..NW`), Google Maps directions URL, and `--winter` check against `scripts/seasonal_roads.json`, road-name keywords, and `< 20 mph` threshold. Re-route flagged winter shortcuts via `geo.py route --via <lat,lng>`.
4. **Spot-check one route per target against Google Maps** (note any `> 20%` delta in Methodology).

---

## Step E: Write the Compact 3-Tab Google Sheet (`gsheets` CLI)

```bash
python3 <skill-dir>/scripts/sheet_writer.py write \
  --input <scratch>/trip_enriched.json \
  --title "[<Base>p] <Mon D-D> · <ShortTrip>" \
  --drive-folder "<AIRBNBS_SUBFOLDER_ID>"
```

- **Tab 1 — `Search Logic & Methodology`**: Trip parameters (base + stretch headcount, filters, qualifying & stretch-compatible counts), verified target coordinates, extra-guest fee caveat, location estimate logic, and top 5 listing notes.
- **Tab 2 — `Qualifying`**: Listings passing every hard filter, sorted by **`Per Person (USD @ base)` ascending** (ties broken by primary drive time).
- **Tab 3 — `Full Market Scan (All N)`**: Every scanned listing with `Qualifies` (`YES` / `NO`) and exact fail reason.
- **Independent Agent Rating (Required):** Every listing receives an **`Agent Rating (1–10)`** (`agent_rating` + `agent_rationale`, rendered as `X.X/10 — <1-line why>`) independently weighing all of the user's trip criteria (value per person, real-bed comfort & room privacy, bathroom ratio, proximity/shuttle to the primary destination, amenities like private/shared hot tubs, review strength, and cancellation terms) to show what the agent recommends.
- **Clean Columns (Primary Target Only by Default):** `Title (Airbnb Link) · Agent Rating (1–10) · Location · Estimated Address (Near Road, Town) · [To <Primary Target> (...)] · Qualifies · Stretch Max (Base -> Stretch) · Baths (G/B) · Big Beds · Sleeps · Stay Total (USD) · Per Night (USD) · Per Person (USD @ Base) · Rating · Cancellation · Bed Breakdown · Notes`.
  - **Column A (`Title`) is the clickable Airbnb link:** `=HYPERLINK("<airbnb_url>", "<Title>")` — no redundant trailing `Link` column.
  - **Bathroom detection:** Always extract numeric `bathrooms` (e.g., `2`, `2.5`, `4.5`; `half-bath` = `0.5`) from the overview subtitle (`X guests · Y bedrooms · Z beds · W baths`), search card text, or embedded HTML JSON so `Baths (G/B)` is always populated.
  - **Omit `Est. GPS` and `Nearest Target`** from the Google Sheet (keep coordinates in `<scratch>/trip_enriched.json` for zero-rescrape follow-ups).
  - **Only include distance columns for explicitly requested target(s)** — default to the **primary destination only** unless the user asks for additional targets.
- **Target cell formula:** `=HYPERLINK("<gmaps dir link>", "<X.X> mi / ~<Y> min <Dir>[ · winter route]")` (written via `gsheets mutate batch --value-input USER_ENTERED`, with frozen header row & auto-sized columns).
- **Collaborative Sharing (Mandatory):** After running the pre-output privacy scrub (zero personal PII), automatically set **anyone with the link can edit** (`gdrive mutate share <FILE_ID> --type anyone --role writer`) on every individual Google Sheet and companion Doc created by `/xi-travel` (keep parent trip folders and `_Archive/` private by default).
- **Clickable Hyperlink Guardrail & Verification (Mandatory):** Never apply a broad `repeatCell` `textFormat` sweep over hyperlink columns without preserving `hyperlinkDisplayType: "LINKED"` — doing so silently turns `=HYPERLINK(...)` cells into non-clickable `PLAIN_TEXT`. When styling sheets via `raw-batch`, write clickable columns (Col A Airbnb links & `To <Target>` Google Maps links) as native rich-text hyperlinks (`textFormat.link: {"uri": ...}` + `hyperlinkDisplayType: "LINKED"`), then verify click-through with `gsheets readonly read-links <SHEET_ID> "Qualifying!A2:I2"` and `gsheets readonly inspect-cell` confirming `hyperlinkDisplayType: "LINKED"`.
- **Trip Folder, Mobile-First Naming & Auto-Archiving:**
  - Save active Airbnb sheets inside `Travel / <Trip Name Year> / Airbnbs/` (with `PROJECT_STATUS.md` at `Travel / <Trip Name Year>/`).
  - Use **iOS-friendly front-loaded titles** so key details fit inside the first ~24–29 characters: **`[<Guests>p] <Mon D-D> · <ShortTrip>`** (optional compact filter tag after dates, e.g., `[10-12p] Feb 5-10 (HotTub) · Steamboat`).
  - When headcount or core search criteria pivot (e.g., `6p` → `10-12p`), automatically move superseded sheets into `Airbnbs/_Archive/` so `Airbnbs/` only shows active options on mobile.

---

## Step F: Summary Back to the User

Return:
1. A compact table of the **top 3–5 qualifying picks** (base `$/person`, **Stretch Max**, baths, rating, drive time to each target, cancellation, and main catch).
2. Clickable **Google Sheet URL(s)** inline.
3. **Assumptions & coverage** (dates, base & stretch headcount, filters, `X of Y qualified`, `Z stretch-compatible`), plus an offer to pivot headcount (`"What if we grow to 10?"`), re-price top stretch finalists at exact `adults=<stretch>`, or add another target with zero re-scraping.

---

## Follow-Up Commands (Zero Re-Scraping)

| User Says | Action (Using Cached `<scratch>/trip_enriched.json`) |
| :--- | :--- |
| `"We might grow to 8 or 10 people"` | `sheet_writer.py recompute --input trip_enriched.json --group-size 10 --no-sofa-beds` → instant re-rank & sheet update (plus optional 1-click browser re-price of top 3–5 finalists at `adults=10` to check extra-guest fees) |
| `"Also check distance to <place>"` | `geo.py add-target --input trip_enriched.json --query "<place>" --label "<Label>"` → `sheet_writer.py write` |
| `"Need at least 2 baths / ≤ 3 per bath"` | `sheet_writer.py recompute --min-bathrooms 2 --max-guests-per-bath 3` |
| `"Loosen the bed rule / allow sofa beds"` | `sheet_writer.py recompute --allow-sofa-beds` or `--max-shared-big-beds 3` |
| `"Only within 15 min of <target>"` | `sheet_writer.py recompute --max-drive-min 15` |
