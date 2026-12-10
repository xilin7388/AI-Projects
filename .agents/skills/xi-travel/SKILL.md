---
name: xi-travel
description: >-
  Researches Airbnb stays for any trip: scans available listings for exact
  dates and guest count via the browser subagent (or pasted Airbnb URLs),
  extracts room-by-room bed layouts, practical sleeping capacity, real checkout
  totals, and exact ratings, turns Airbnb's approximate map circle into one GPS
  estimate per listing, computes driving distance, time, and compass direction
  to one or more target locations (with a seasonal road-closure check), and
  writes a formatted 3-tab Google Sheet ranked by price per person. Use when
  the user invokes /xi-travel or asks to find, compare, or map Airbnbs near one
  or more places. Don't use for hotels, Vrbo, flight comparisons (use
  xi-flight-table), or restaurant bookings (use xi-reservation).
---

# Airbnb Trip Planning & Multi-Target Stay Research (`/xi-travel`)

General-purpose **Airbnb stay research** for any destination and any number of target locations (ski lodge, wedding venue, beach, transit hub, friend's rental). Computes **one GPS estimate per listing** and reuses it across every target location, so follow-up target additions or filter tweaks require **zero re-scraping**.

**Locked v1.1 scope:** Airbnb only · 1 to N target locations · rank qualifying homes by **price per person (cheapest first)** · no scheduled price re-checks.

## Helper Scripts

Resolve paths relative to this `SKILL.md`:
- [`scripts/geo.py`](./scripts/geo.py) — Zero-dependency Python 3 CLI for Nominatim geocoding/reverse-geocoding (rate-limited ≤ 1 req/s, cached), Airbnb coordinate extraction, OSRM multi-target driving routes, compass bearings, seasonal road checks, and no-rescrape target recomputation.
- [`scripts/seasonal_roads.json`](./scripts/seasonal_roads.json) — Extensible database of known seasonal/winter-closed roads plus road-name heuristics and speed thresholds.
- [`scripts/extract_listing.js`](./scripts/extract_listing.js) — Browser DOM extractor for Airbnb search result cards and listing detail pages.
- [`scripts/sheet_writer.py`](./scripts/sheet_writer.py) — Zero-dependency Python 3 CLI that builds the 3-tab Google Sheet (`Search Logic & Methodology`, `Qualifying`, `Full Market Scan (All N)`) with `=HYPERLINK(...)` target cells and writes via `gsheets` CLI.

---

## Step 0: Gather Trip Inputs (Ask Only for What's Missing)

| Input | Example | Default if Omitted |
| :--- | :--- | :--- |
| **Destination / search area** | `"Lake Tahoe, CA"` or list of towns | Required (if only targets are given, build a bounding box around them + `0.1°`) |
| **Dates** | `Mar 6 – Mar 8, 2027` (`YYYY-MM-DD`) | Required |
| **Group size** | `8 adults` | Required |
| **Target locations (1 to N)** | `Primary: Heavenly Village` · `Grocery: Safeway Stateline` | At least 1 required; each gets a short label; **first is Primary** |
| **Max drive time to primary** | `≤ 20 min` | Optional filter (distances still shown) |
| **Sleeping rule** | `≤ 3 large beds` or `≥ 4 bedrooms` | Optional hard filter — **ask once** (in practice, often filters out >50% of listings) |
| **Budget cap per person** | `≤ $200 / person` | Optional hard filter |
| **Must-haves (notes only)** | `hot tub, parking, pets` | Noted per listing, not a hard filter |
| **Season** | Inferred from dates | Winter (`Nov–Apr` in cold/mountain regions) enables the seasonal road check |

---

## Step A: Geocode Every Target Location Once

Run `geo.py geocode` for each target location:

```bash
python3 <skill-dir>/scripts/geo.py geocode \
  --query "Heavenly Village, South Lake Tahoe, CA" \
  --label "Heavenly Village"
```

1. **Show the resolved coordinates and matched place name back to the user** (1 line per target) before scraping, and spot-check the primary target against a Google Maps link.
2. Save `targets = [{label, address, lat, lng}]` into the run's JSON state file (e.g., `<scratch>/trip_scan.json`). Every downstream step loops over `targets`, so adding a target later only re-runs Step D + Step E.

---

## Step B: Scan Airbnb (Browser Subagent or Pasted URLs)

### Default: Built-in `browser` Subagent (`Model: "flash"`)
1. Build the search URL using the bounding box around the area or `targets` padded by `±0.1°` (widen if fewer than 10 listings return):
   ```text
   https://www.airbnb.com/s/<Area>/homes?checkin=YYYY-MM-DD&checkout=YYYY-MM-DD&adults=<N>&search_type=user_map_move&ne_lat=<>&ne_lng=<>&sw_lat=<>&sw_lng=<>
   ```
2. Delegate to the `browser` subagent (`Model: "flash"`) to:
   - Open the search URL, paginate until a page adds no new `/rooms/<id>` listings, and deduplicate by `room_id`.
   - Use the card extraction logic in `scripts/extract_listing.js` to capture every `room_id`, title, and date-specific link:
     `https://www.airbnb.com/rooms/<id>?check_in=YYYY-MM-DD&check_out=YYYY-MM-DD&adults=<N>`.
3. **Read-only guardrail:** Never click Reserve, message a host, enter payment details, or bypass CAPTCHAs. If Airbnb prompts for login or a bot check, pause and ask the user.

### Fallback: Pasted Airbnb URLs
If the user pastes a list of Airbnb URLs directly (or browser access is unavailable), skip search pagination and proceed directly to Step C with those room IDs.

---

## Step C: Extract Real Details for Each Listing

Open each date-specific listing URL (via `browser` subagent using `scripts/extract_listing.js`) and capture:

| Field | Source | Rule |
| :--- | :--- | :--- |
| **Title** | `h1` | Replace `/` or `|` with `-` before writing to tables |
| **Town** | Listing location line | Plain `Town, State` |
| **Bed breakdown** | `[data-section-id="SLEEPING_ARRANGEMENT_WITH_IMAGES"]` / `…_DEFAULT` (click carousel "next" if truncated; fallback to text after `"Where you'll sleep"`) | Room by room, e.g., `Bedroom 1: 1 king; Bedroom 2: 1 double, 1 bunk bed` |
| **Big Beds** | Count of `king + queen + full/double` | Whole number (`0` format) |
| **Sleeps (practical)** | Realistic head-count judgment, not Airbnb's inflated guest max | e.g., `"lists 10, sleeps 8 comfortably unless couples share"` — explain in `Notes` |
| **Price** | **Checkout total for exact dates** (reserve panel / total before taxes), never the search-card nightly teaser | Compute `Stay Total`, `Per Night`, `Per Person` (÷ group size). If hidden, write `n/a (price hidden)` with reason. Never invent prices. |
| **Rating** | Exact score + review count, e.g., `4.94 (88)` | Or `New / Unrated`. Never treat `"Guest favorite"` badges as ratings. |
| **Amenities** | `"What this place offers"` | Flag user's must-haves in `Notes` |
| **Cancellation** | Reserve panel | Note free-cancellation deadline in `Notes` |
| **Approx. Coordinates** | Embedded `(lat, lng)` from listing page / map pin | Bind strictly to that row's own `room_id`; accept **only** points inside the search bounding box. |

---

## Step D: One GPS Estimate per Listing → Route to Every Target

Airbnb hides exact street addresses until booking and shows a blurred map circle. Work out **one GPS estimate per listing** and reuse it for all targets via `geo.py`:

```bash
python3 <skill-dir>/scripts/geo.py enrich \
  --input <scratch>/trip_scan.json \
  --output <scratch>/trip_enriched.json \
  --winter   # omit in non-winter / flat city trips
```

What `geo.py enrich` performs automatically:
1. **Reverse-geocode once per listing:** Nominatim `reverse?zoom=17` (≤ 1 req/s, cached by 3-decimal lat/lng) → `Near <road>, <town>`.
2. **Loop over every target in `targets[]`:**
   - **OSRM driving route:** miles (`metres / 1609.344`), rounded minutes, and compass direction (`N/NE/E/SE/S/SW/W/NW`) from target to listing. Fallback: straight-line × 1.3 labelled `(est.)`.
   - **Seasonal road check (when `--winter` is enabled):** Flags routes matching `scripts/seasonal_roads.json`, road-name keywords (`Notch`, `Gap`, `Pass`, `Forest Rd`, `Class 4`, `Seasonal`), or average speed `< 20 mph`. For any flagged route, re-route via a main-road waypoint (`geo.py route --via <lat,lng>`), report the safe winter route as primary (`· winter route`), and log the closed shortcut + source in `Notes` and the Methodology tab.
   - **Google Maps link:** `https://www.google.com/maps/dir/?api=1&origin=<lat>,<lng>&destination=<url-encoded target>`.
3. **Spot-check one route per target against Google Maps.** If OSRM differs by `> 20%`, note it in `Search Logic & Methodology`.
4. **Nearest Target:** Automatically records which target has the shortest drive time.

---

## Step E: Write the 3-Tab Google Sheet (`gsheets` CLI)

Generate and publish the sheet via `scripts/sheet_writer.py` (which uses `gsheets` CLI):

```bash
python3 <skill-dir>/scripts/sheet_writer.py write \
  --input <scratch>/trip_enriched.json \
  --title "<Area> Airbnbs — <Dates> (<Group> Guests)"
```

- **Tab 1 — `Search Logic & Methodology`** (`Category | Rule | Details`): Trip Parameters, Target Locations (with coordinates + Google Maps check), Sheet Columns & Formatting, Location Estimate Logic (including seasonal road findings + sources), and Key Listing Notes (top 4–5 picks).
- **Tab 2 — `Qualifying`**: Listings passing every hard filter, sorted by **`Per Person (USD)` ascending** (ties broken by drive time to primary target).
- **Tab 3 — `Full Market Scan (All N)`**: Every scanned listing with `Qualifies` (`YES` / `NO`) and exact fail reason.
- **Columns:** `Title · Location · Estimated Address (Near Road, Town) · Est. GPS · [To <Label> (<short address>) ...] · Nearest Target · Qualifies · Big Beds · Sleeps · Stay Total (USD) · Per Night (USD) · Per Person (USD) · Rating · Bed Breakdown · Notes · Link`.
- **Target cell formula:**
  ```excel
  =HYPERLINK("<gmaps dir link>", "<X.X> mi / ~<Y> min <Dir>[ · winter route]")
  ```
- **Verify formulas:** Spot-check with `gsheets readonly read <SHEET_ID> "Qualifying!A1:Z5" --value-render-option FORMULA` to confirm every target cell is a working `=HYPERLINK`.
- **Existing sheet edits:** Always fresh-pull first (`gsheets readonly read`), diff, and preserve manual user edits.

---

## Step F: Summary Back to the User

Return:
1. A compact table of the **top 3–5 qualifying picks** (price/person, rating, drive time to each target, practical sleeps, and the main catch).
2. The clickable **Google Sheet URL** inline.
3. The **assumptions & pass/fail count** (dates, group size, filters, targets, seasonal check on/off, e.g., `8 of 19 qualified`) plus an offer to tweak filters or add another target without re-scraping.

---

## Follow-Up Commands (Zero Re-Scraping)

| User Says | Action (Using Stored `<scratch>/trip_enriched.json`) |
| :--- | :--- |
| `"Also check distance to <place>"` | `geo.py geocode` → `geo.py add-target` → `sheet_writer.py` appends 1 target column from stored `Est. GPS` |
| `"Make <place> the primary"` | Reorder `targets[0]` → re-rank ties & refresh summary |
| `"Loosen the bed rule to ≤ 4"` | Recompute `Qualifies` from stored `big_beds` → update tabs |
| `"Only within 15 min of <target>"` | Filter on stored drive times → update `Qualifying` tab |
