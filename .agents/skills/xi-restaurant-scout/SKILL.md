---
name: xi-restaurant-scout
description: >-
  Discovers and vets physical places worldwide (restaurants, bars, cafes,
  bakeries, spas, hotels, golf courses, shops, and attractions) using local
  gosom/google-maps-scraper (Fast Mode, zero API key) with optional spatial
  Michelin Guide CSV tagging and walkable nearby-venue pairings (e.g., dinner
  plus cocktail/sake bars). Use whenever the user invokes /xi-restaurant-scout or
  asks to find, filter, compare, or verify local restaurants, bars, cafes,
  non-Michelin neighborhood gems, or Michelin-tagged dining options with live
  ratings, review counts, opening hours, and Google Maps links. Do not use for
  flight/hotel fare pricing or automated reservation booking/sniping.
---

# Restaurant & Place Scout (`/xi-restaurant-scout`)

Fast, zero-API-key local place discovery combining **`gosom/google-maps-scraper`** (live Google ratings, review counts, addresses, websites, and day-by-day opening hours) with optional spatial tagging against the monthly-updated **`ngshiheng/michelin-my-maps`** global Michelin Guide CSV (20,000+ restaurants worldwide).

Works equally well for **non-Michelin searches** (coffee shops, cocktail bars, casual neighborhood eats, spas, golf, bakeries, hotels, shops) and **Michelin-tagged dining searches**.

## Helper Script

All scraping, NDJSON parsing, Michelin CSV caching/auto-refresh (>30 days), Haversine spatial matching, and walkable venue pairing are bundled in [scripts/place_scout.py](./scripts/place_scout.py) (Python 3 stdlib only, zero pip dependencies).

Resolve the script path relative to this `SKILL.md` file when invoking it.

## Step 0: Preflight (`doctor`)

Run once per session if unsure whether the local binary or Michelin CSV is present:

```bash
python3 <skill-dir>/scripts/place_scout.py doctor
```

- If `google_maps_scraper_ok` is `false`, install the prebuilt binary using the `install_hint` command printed by `doctor` (downloads the native release binary to `~/.local/bin/google-maps-scraper` — no Go toolchain needed).
- `michelin_my_maps.csv` (~20k rows, updated monthly around the 2nd–4th on GitHub) auto-downloads to `~/.cache/antigravity-toolkit/michelin_my_maps.csv` and auto-refreshes if older than 30 days.

## Step 1: Choose the Right Mode

Pick the `--michelin` mode based on what the user actually asked for:

| User Request Type | `--michelin` Flag | What Happens |
| :--- | :--- | :--- |
| **General dining / "best spots" / mixed budget** | `tag` *(default)* | Scrapes live Google Maps and **tags** Michelin matches (`3 Stars`, `2 Stars`, `1 Star`, `Bib Gourmand`, `Selected`, price, inspector notes) while **keeping strong non-Michelin gems** right alongside them. |
| **Explicitly Michelin-focused dining** | `only` *(or `michelin` subcommand)* | Restricts results to Michelin Guide restaurants (either instant offline CSV filtering via `michelin`, or live Google-enriched Michelin spots via `search --michelin only`). |
| **Non-Michelin / non-restaurant places** *(bars, cafes, bakeries, spas, golf, hotels, gyms, shops, casual street food)* | `off` | Skips Michelin CSV completely for clean, fast general place discovery. |

## Step 2: Run the Search

> **Critical Fast Mode Rule:** `google-maps-scraper -fast-mode` parses Google Maps *list* payloads. Always pass **category/type queries** (e.g., `"thai restaurant,korean restaurant"`, `"specialty coffee,bakery"`, `"cocktail bar,wine bar"`), **never** single-venue exact restaurant names (which redirect to a single-place page and return empty results in Fast Mode).

### Example A — Dining with Automatic Michelin Tagging + Walkable Drinks

```bash
python3 <skill-dir>/scripts/place_scout.py search \
  --queries "korean restaurant,thai restaurant,vietnamese restaurant" \
  --geo "40.7290,-73.9860;40.7355,-74.0035;40.7425,-73.9890" \
  --radius 1200 \
  --michelin tag \
  --min-rating 4.5 --min-reviews 150 \
  --min-lat 40.7270 \
  --days sun,mon,tue,wed,thu \
  --pair-queries "cocktail bar,speakeasy bar,wine bar" \
  --pair-radius 500 --pair-strict-bars \
  --sort michelin --limit 20
```

### Example B — Non-Michelin / General Places (`--michelin off`)

```bash
python3 <skill-dir>/scripts/place_scout.py search \
  --queries "specialty coffee,matcha cafe,bakery" \
  --geo "40.7145,-73.9570" \
  --radius 1500 \
  --michelin off \
  --min-rating 4.6 --min-reviews 100 \
  --days sat,sun \
  --sort rating --format markdown --limit 15
```

### Example C — Instant Offline Michelin Filter (Zero Network)

```bash
python3 <skill-dir>/scripts/place_scout.py michelin \
  --location "Bangkok" \
  --award "Bib Gourmand,1 Star" \
  --cuisine "thai" \
  --limit 25
```

### Key Flags Reference
- `--geo`: One or more `lat,lon` centers separated by `;` (runs parallel Fast Mode sweeps and deduplicates automatically).
- `--min-lat` / `--max-lat` / `--min-lon` / `--max-lon` and `--address-contains`: Enforce hard neighborhood/borough boundaries cleanly (e.g., `--min-lat 40.7270` excludes SoHo/Chinatown south of Houston St in Manhattan).
- `--days` + `--require-open-all-days`: Inspect opening hours and flag or filter closures on specific weekdays (especially Monday/Tuesday restaurant and cocktail bar closures).
- `--pair-queries` + `--pair-radius` + `--pair-strict-bars`: Finds walkable secondary venues (e.g., cocktail/sake/wine bars or dessert/coffee stops) within N meters of each primary result, computing walking minutes and checking open days.
- `--sort`: `rating` (default — best for non-Michelin), `reviews`, or `michelin` (surfaces Michelin-tagged picks first while retaining top non-Michelin spots below).

## Step 3: Optional Deep Written Reviews & Booking Verification

- **Booking channels (Resy / OpenTable / Tock):** For top dining finalists, use `search_web` to confirm which reservation platform each uses and note party-size/lead-time realities. Never run automated reservation snipers.
- **Deep written reviews (only for 2–5 finalists when user asks what to order / pros & cons):** Run `google-maps-scraper` *without* `-fast-mode` and *with* `-extra-reviews` (requires one-time Chromium download via `PLAYWRIGHT_INSTALL_ONLY=1 ~/.local/bin/google-maps-scraper`). Keep queries narrow to avoid slow crawls or rate limits.

## Output Checklist

Before replying to the user:
1. Include a clickable **Google Maps link** (`maps_link` from script output) for **every** recommended place and paired venue.
2. Explicitly flag **closed days** and **closing times** relevant to the user's target date(s) (never recommend a bar that closes at 9 PM for post-dinner drinks).
3. Clearly distinguish **Michelin-tagged** spots (with Award + Price + key dish highlights from `description`) from **non-Michelin** discoveries.
4. Keep any exported Google Doc or shareable summary strictly topic-scoped and free of personal PII or local file paths.
