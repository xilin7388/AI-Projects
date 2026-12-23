---
name: xi-restaurant-scout
description: >-
  Discovers and vets restaurants, cocktail bars, cafes, bakeries, rooftops, and
  general physical places worldwide using local gosom/google-maps-scraper (Fast
  Mode or Web UI CSVs, zero API key), optional spatial Michelin Guide CSV
  tagging, walkable venue pairings, personal Apple Notes Taste Profile Index
  (with Taste Fit scoring against the user's saved food list), parallel 60-day
  deep review audits via run_workflow, and automatic conversion of CSV/search
  outputs into clean, formatted Google Sheets. Use whenever the user invokes
  /xi-restaurant-scout, shares a google-maps-scraper CSV or Job ID, or asks to
  find, filter, compare, audit recent reviews for, export, or discover
  dining/bar/place options. Do not use for flight/hotel fare pricing or
  automated reservation booking/sniping.
---

# Restaurant & Place Scout (`/xi-restaurant-scout`)

Fast, zero-API-key place discovery combining:
1. **`gosom/google-maps-scraper`** — live Google ratings, review counts, addresses, websites, and day-by-day opening hours.
2. **`ngshiheng/michelin-my-maps`** — optional spatial tagging against 20,000+ global Michelin Guide restaurants (auto-refreshed monthly).
3. **Personal Taste Profile Index** (`~/.gemini/data/food_taste_index.json`, synced from the user's local Apple Note) — automatically recognizes places already saved, lets you filter them out (`--exclude-known`), pairs dinners with nearby saved Tier 1/2 cocktail bars + favorite drink notes (`--pair-with-favorites`), and powers look-alike recommendations anywhere in the world (`taste_index.py similar` / `profile`).

Works equally well for **non-Michelin searches** (cocktail bars, coffee shops, bakeries, rooftops, spas, golf, casual eats) and **Michelin-tagged dining**.

## Helper Scripts

Resolve paths relative to this `SKILL.md`:
- [scripts/place_scout.py](./scripts/place_scout.py) — Google Maps Fast Mode search, Michelin tagging (`tag`/`only`/`off`), walkable pairings, and Taste Index awareness.
- [scripts/taste_index.py](./scripts/taste_index.py) — Apple Notes parser/sync, Taste DNA summary (`profile`), and anchor-trait lookup (`similar`).
- [scripts/export_sheet.py](./scripts/export_sheet.py) — Converts raw `google-maps-scraper` CSVs (file paths or Web UI Job IDs) or `place_scout.py search --format json` outputs into a cleaned local CSV and a formatted, readable Google Sheet via `gsheets`/`gdrive`.
- [scripts/review_audit_workflow.py](./scripts/review_audit_workflow.py) — Reusable `run_workflow` script that fans out 2–4 parallel `browser` agents (`model="flash"`) to audit >5 chronological reviews (default: last 60 days, sorted by **Newest**) for Fast Mode finalists, returning N-day star averages, deltas vs. overall rating, optional `local_lang` native-vs-English review splits & hype-divergence flags, star histograms, and recurring praise/complaints/dishes.
- [scripts/local_guides.py](./scripts/local_guides.py) + [data/local_guides.json](./data/local_guides.json) — Country-specific local food-guide registry & CLI (`resolve`, `list`, `check-divergence`) mapping non-US destinations to their highest-signal local review platforms (e.g., **Wongnai** for Thailand, **Foody** & **Riviu** for Vietnam, **Tabelog** for Japan, **Naver/Blue Ribbon** for Korea, **Le Fooding/Gambero Rosso/Guía Repsol** for Europe) plus MICHELIN and local-language Google Maps weighting.

All scripts use Python 3 stdlib only (zero pip dependencies) and keep all personal taste data strictly outside Git at `~/.gemini/data/food_taste_index.json`.

## Step 0: Preflight & Taste Freshness Check

```bash
python3 <skill-dir>/scripts/place_scout.py doctor
python3 <skill-dir>/scripts/taste_index.py status
```

- If `google_maps_scraper_ok` is `false`, install the prebuilt binary using `doctor`'s `install_hint` (no Go toolchain needed).
- `michelin_my_maps.csv` auto-downloads to `~/.cache/antigravity-toolkit/michelin_my_maps.csv` and auto-refreshes if >30 days old.
- On macOS, if `taste_index.py status` reports `"in_sync": false` (the user edited their Apple Note), run incremental sync (`python3 <skill-dir>/scripts/taste_index.py sync`) before searching so newly added restaurants/drinks are picked up immediately.
- Whenever presenting a shortlist or comparison table in chat and the Taste Profile Index is available, run `python3 <skill-dir>/scripts/taste_index.py profile` (if not already loaded in the current session) so you can score a **`Taste Fit`** column for every recommended venue against the user's personal food list and Taste DNA.
- On Cloud Remote Agents without Apple Notes access, load the synced private JSON mirror if present (or run `place_scout.py search --no-taste` cleanly).

## Step 1: Choose the Right Mode

| User Request Type | Key Flags | What Happens |
| :--- | :--- | :--- |
| **General dining / mixed budget** | `--michelin tag` *(default)* | Live Google Maps sweep + Michelin badges + keeps top non-Michelin spots alongside them, tagging any place already in the user's Taste Index. |
| **Brand-new discoveries only** | `--exclude-known` | Filters out venues already saved in the user's Apple Note so every recommendation is net-new. |
| **Dinner + walkable drinks (new or saved Tier 1/2 bars)** | `--pair-queries "cocktail bar,speakeasy bar,wine bar" --pair-strict-bars --pair-with-favorites` | Surfaces both nearby saved Tier 1/2 cocktail bars (with favorite drink reminders) and top-rated new bars within `--pair-radius` meters. |
| **Michelin-focused dining** | `--michelin only` *(or `michelin` subcommand)* | Filters strictly to Michelin Guide entries (offline CSV or live Google-enriched). |
| **Non-Michelin / general places** *(bars, cafes, bakeries, rooftops, spas, golf, hotels)* | `--michelin off` | Skips Michelin CSV completely for clean, fast place discovery. |
| **Hot new openings (enabled by default)** | `--new-min-rating 4.5 --new-min-reviews 15` *(auto-on; opt out with `--no-new-openings`)* | Automatically includes high-rated recent openings (e.g., 15–99 reviews at 4.5★+) in both main sweeps and walkable `--pair-queries` bars, tagged `new_opening: true`, so buzzworthy newcomers aren't silently dropped by a `100+` review floor. |
| **"Find spots like X / matching my taste"** | Run `taste_index.py profile` or `taste_index.py similar --query "<anchor>"` first | Extracts the anchor's vibe/flavor/cuisine DNA, then uses those traits to query and rank candidates (works in NYC or any travel city worldwide). |
| **Deep / recent review audit** *(last 30/60/90 days, review sentiment, must-order dishes, or reviews as an output)* | Stage 1: `place_scout.py search` (Fast Mode) → Stage 2: `run_workflow` with `scripts/review_audit_workflow.py` | Discovers candidates in Fast Mode first, then fans out 2–4 parallel `browser` workers on the top 5–15 finalists to pull chronological **Newest** reviews beyond `gosom`'s 5-review anonymous cap. |
| **International / non-US dining** *(Thailand, Vietnam, Japan, Korea, Taiwan, Europe, etc.)* | Step 1B: `local_guides.py resolve --city "<city>"` + pass `local_lang` to `review_audit_workflow.py` | Runs country-specific local review guides (e.g., Wongnai, Foody, Riviu, Tabelog) + MICHELIN Bib Gourmand/Stars + local-language-weighted Google Maps; flags & scores down TripAdvisor or English-only IG hype. |

## Step 1B: International Local-Guides Gate (Mandatory Outside the US)

Whenever scouting restaurants, cafes, or street food **outside the US**:
1. Run `python3 <skill-dir>/scripts/local_guides.py resolve --city "<city>"` (or `--country "<country>"`) first to load the country's weighted local platforms, `local_lang` code, search templates, and optional local CLIs (e.g., `tabelog-pp-cli` for Japan).
2. Vet finalists through the returned **local platforms** (e.g., **Wongnai** in Thailand; **Foody** & **Riviu** in Vietnam; **Tabelog** in Japan) + **MICHELIN Guide** (`--michelin tag`) + **local-language-weighted Google Maps** (pass `"local_lang": "<code|th|vi|ja|ko>"` into `review_audit_workflow.py` so native-language reviews are weighted 3× over English-only reviews).
3. **Anti-Hype Rule:** TripAdvisor and English-only Instagram/TikTok hype alone never qualify a spot. If local platform scores or native-language Google reviews diverge from English hype (e.g., a 4.2★ with heavy Thai reviews vs. a 4.8★ English-only spot), **flag the divergence plainly and score the hyped spot down** in a **`Local Signal`** column.

## Step 2: Run the Search

> **Critical Fast Mode Rule:** `google-maps-scraper -fast-mode` parses Google Maps *list* payloads. Always pass **category/type queries** (e.g., `"thai restaurant,korean restaurant"`, `"cocktail bar,speakeasy bar"`, `"specialty coffee,bakery"`), **never** single-venue exact names (which redirect to a single-place page and return empty in Fast Mode).

> **Live Open-Status Rule (No Closed Venues):** If a candidate surfaced via web search does **not** appear in live `place_scout.py` Google Maps results—or has missing/unverified hours—treat that as a closure red flag and explicitly verify its live operational status (`open` vs. `temporarily closed` / `permanently closed`) before including it. Never invent `(est.)` ratings or assume open hours. **Silently exclude** any temporarily or permanently closed venue (do not list or mention it in the response unless the user specifically asked about it).

### Example A — Net-New Dinner + Nearby Saved Tier 1/2 Bars & New Bars

```bash
python3 <skill-dir>/scripts/place_scout.py search \
  --queries "korean restaurant,thai restaurant,vietnamese restaurant" \
  --geo "40.7290,-73.9860;40.7355,-74.0035;40.7425,-73.9890" \
  --radius 1200 --michelin tag --exclude-known \
  --min-rating 4.5 --min-reviews 150 --min-lat 40.7270 \
  --days sun,mon,tue,wed,thu \
  --pair-queries "cocktail bar,speakeasy bar,wine bar" \
  --pair-radius 500 --pair-strict-bars --pair-with-favorites \
  --sort michelin --format markdown --limit 15
```

### Example B — Non-Michelin Search (`--michelin off`)

```bash
python3 <skill-dir>/scripts/place_scout.py search \
  --queries "specialty coffee,matcha cafe,bakery" \
  --geo "40.7145,-73.9570" --radius 1500 --michelin off \
  --min-rating 4.6 --min-reviews 100 --days sat,sun \
  --sort rating --format markdown --limit 15
```

### Example C — Look-Alike Scouting From Taste Index

```bash
python3 <skill-dir>/scripts/taste_index.py similar --query "Angel"
python3 <skill-dir>/scripts/taste_index.py profile
```

Use the returned `vibe_tags`, `flavor_drink_tags`, `food_style_tags`, and `taste_dna` to craft targeted `place_scout.py search` queries and score/explain *why* each new candidate matches the user's palate.

## Step 3: Optional Booking Check & 60-Day Deep Review Audit (`run_workflow`)

- **Booking platforms (Resy / OpenTable / Tock):** Use `search_web` on top finalists to confirm reservation channel and party-size/lead-time realities. Never run automated reservation snipers.
- **Why `gosom` Fast Mode stays the default:** Google Maps caps anonymous (logged-out) `google-maps-scraper` sessions at **5 "Most Relevant" reviews per venue** (no "Sort by Newest" or pagination). Keep `place_scout.py` (Fast Mode) as Stage 1 for fast, zero-token bulk discovery of overall ratings, review counts, hours, and addresses.
- **Triggering the 60-day deep review audit (`run_workflow`):** Whenever the user's prompt asks for **recent/dated reviews** (e.g., *"last 60 days"*, *"recent ratings"*, *"has quality dropped recently?"*) or asks for **written review synthesis as an output** (star breakdown, praise/complaints, must-order dishes across >5 reviews):
  1. Run Stage 1 (`place_scout.py search --format json`) in **Fast Mode** to narrow down to the **top 5–15 finalists**.
  2. Call `run_workflow` with `ScriptPath: "<skill-dir>/scripts/review_audit_workflow.py"` and `Args`:
     ```json
     {
       "venues": [
         {
           "name": "Example Restaurant",
           "maps_url": "https://www.google.com/maps/search/?api=1&query=...",
           "category": "Korean BBQ",
           "overall_rating": 4.6,
           "total_reviews": 1850
         }
       ],
       "days": 60,
       "max_workers": 3,
       "max_reviews_per_venue": 60
     }
     ```
  3. **Concurrency & auth guardrails:** Keep `max_workers` between **2 and 4** (clamped automatically to `<=4`) to avoid Google Maps rate limits/CAPTCHAs. Because workflow agents cannot pause to prompt for login, Google Maps should already be permitted/signed-in in the browser; if `auth_limited: true` is returned, report that clearly instead of guessing 60-day stats.

## Step 4: Always Convert CSV / Search Outputs to a Readable Google Sheet

Whenever `/xi-restaurant-scout` produces a CSV/search output—or whenever the user shares a raw `google-maps-scraper` CSV path or Web UI Job ID—**always** run `export_sheet.py` to generate a **single-tab (`Ranked Picks`)**, human-readable, styled Google Sheet **rank-ordered top-to-bottom by agent assessment given the user's personal Taste DNA** (best Taste Fit + open target-date availability first, down to closed/non-reservable at the bottom):

- **Single-Tab Schema (`Ranked Picks`):**
  1. **Col A `Restaurant` (frozen):** Restaurant name **hyperlinked directly to Google Maps** (`=HYPERLINK("<maps_url>", "<Name>")`) — no separate `Google Maps` column.
  2. **Col B `Neighborhood`:** Actual **sub-neighborhood / borough** for NYC (e.g., `Flatiron`, `Chelsea`, `NoMad`, `Hell's Kitchen`, `Midtown East`, `Williamsburg (Brooklyn)`, `Long Island City (Queens)`) or district/city for non-NYC searches — never generic `"New York"`.
  3. **Core columns:** `Category`, `Rating`, `Reviews`.
  4. **Unified `<Target Date (Np)> Availability` column** (replaces `Closed Days`, `Status`, and `Prime Slots`): shows **(a)** whether the restaurant is open during the requested day/meal window (`Closed Sun lunch`, `Closed Sundays`, `Walk-in only`, `Phone only`, `N/A (Caterer)`) **and (b)** live reservation results for the requested party size (e.g., `Open · Prime: 11:30 AM, 11:45 AM, 12:00 PM (7 prime / 8 total)` or `Full (Notify only)`).
  5. **Action & reference columns:** `Book` (clickable Resy/OpenTable/Tock/SevenRooms link), `Booking Policy & Notes`, `Hours`, `Address`, `Website`.
  6. **Final column `Michelin`:** Always included as the **very last column** (`3 Stars`, `2 Stars`, `1 Star`, `Bib Gourmand`, `Selected`, or blank).
  7. **Omitted:** No `Price` column, no separate `Google Maps` column, no separate `Closed Days` column, and no raw personal Apple Notes dumps or private calendar events.
- **Complete Inclusion (Mandatory):** When combining `place_scout.py` Fast Mode with curated web picks or live reservation checks (`/xi-reservation`), merge **100% of vetted finalists and scouted venues** into the single `Ranked Picks` tab using `--preserve-order --availability-col "<Date (Np)> Availability"`.

### From a Raw `google-maps-scraper` CSV or Web UI Job ID

```bash
python3 <skill-dir>/scripts/export_sheet.py \
  --input <job-id-or-csv-path> \
  --title "<Descriptive Sheet Title>" \
  --folder-id "<AI AGY folder ID from user rules>"
```

### From a Live `place_scout.py search` Run

```bash
python3 <skill-dir>/scripts/place_scout.py search \
  --queries "specialty coffee,matcha cafe" \
  --geo "40.7447,-73.9485" --radius 2000 --michelin tag \
  --format json --limit 25 \
| python3 <skill-dir>/scripts/export_sheet.py \
  --input - \
  --title "<Descriptive Sheet Title>" \
  --folder-id "<AI AGY folder ID from user rules>"
```

- **Default Drive folder:** Pass `--folder-id` using the user's **`AI AGY`** Drive folder ID from their local personal rules at runtime (or a specific Trip subfolder if the search is for a trip). Never hardcode private Drive folder IDs inside this skill or share the parent `AI AGY` folder itself.
- **Shareable by default:** `export_sheet.py` omits personal Taste Index / Apple Notes columns by default so every Google Sheet is safe to share with friends; pass `--include-taste` only if the user explicitly wants personal saved-favorite tags inside the sheet.
- **Dry-run mode:** Pass `--dry-run` to generate only the cleaned local CSV and preview JSON without creating a Google Sheet.

## Output Checklist

1. Include the clickable **Google Sheet link** whenever CSV/search results are exported, verifying it is a **single-tab (`Ranked Picks`)** sheet rank-ordered by agent assessment given personal Taste DNA, with **every vetted/recommended venue from chat included**, Google Maps hyperlinked on Col A `Restaurant`, real sub-neighborhoods/boroughs, a single collapsed target-date availability column, no `Price` column, and `Michelin` as the final column.
2. Whenever referencing any local file (raw CSV or cleaned `*_clean.csv`), display the **full absolute local file path** visibly in backticks alongside its clickable `file://` link.
3. Include a clickable **Google Maps link** (`maps_link`) for **every** recommended venue and paired bar mentioned in chat.
4. Explicitly flag **closed days** and **closing times** relevant to the user's target night(s).
5. **Include a `Taste Fit` column/assessment** in chat recommendation tables whenever the personal Taste Profile Index is available — give each venue a clear fit tier (e.g., `High / Strong / Medium / Low`) plus a concise 1-line rationale grounded in the user's Taste DNA (cuisine gravity, craft/hospitality level, vibe, or flavor profile) alongside whether it is **Michelin-tagged**, a **Saved Favorite** (with favorite drink reminders when pairing Tier 1/2 bars), a **New Opening** (`new_opening: true` / low review count), or **Net-New**.
6. Keep any exported Google Sheet, Google Doc, or shareable summary strictly topic-scoped and free of personal PII, private note dumps, or local file paths (omit personal Taste Index / Taste Fit columns from shareable Sheets unless the user explicitly asks to include them).
7. **Zero closed venues:** Confirm every recommended place is actively open (neither temporarily nor permanently closed) and silently omit any closed venues without mentioning them (unless the user explicitly asked about a specific venue).
8. **International `Local Signal` column:** For non-US destinations, include a `Local Signal` column citing the country's primary local platform(s) (Wongnai, Foody, Riviu, Tabelog, etc.), MICHELIN status, and native-language Google review share/divergence flags.
