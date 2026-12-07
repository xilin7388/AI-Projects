# Food & Dining Vertical — Open-Source Scrapers, Aggregators & MCP Servers

*Verified against GitHub API & repository contents on **2026-12-07**. Every URL, star count, commit date, license, and code-health check below was verified directly via `gh api` (no unverified search-snippet metrics).*

---

## Executive Snapshot (TL;DR)

| Sub-Vertical | Best Repo to Borrow / Wrap | Maturity (Dec 2026) | Build vs. Borrow Call |
|---|---|---|---|
| **Google Maps (No API Key)** | [`gosom/google-maps-scraper`](https://github.com/gosom/google-maps-scraper) (★8,669 · MIT) | High — built-in MCP + Agent Skill | **Use As-Is** |
| **Google Maps (Official API MCP)** | [`cablate/mcp-google-map`](https://github.com/cablate/mcp-google-map) (★509 · MIT) | High — 18 tools + 3 Skills + CLI | **Use As-Is** |
| **Multi-Network Reservations & Food CLIs** | [`mvanhorn/printing-press-library`](https://github.com/mvanhorn/printing-press-library) (★2,185 · Apache-2.0) & [`omarshahine/restaurant-cli`](https://github.com/omarshahine/restaurant-cli) (★14 · MIT) | Active 2026 — fragile under anti-bot | **Fork/Wrap (read-only + human handoff)** |
| **Michelin Guide Database** | [`ngshiheng/michelin-my-maps`](https://github.com/ngshiheng/michelin-my-maps) (★62 · MIT) | High — auto-updated CSV (2019–present) | **Fork/Wrap as local query Skill** |
| **Japan Dining (Tabelog / TableCheck)** | [`narumiruna/gurume`](https://github.com/narumiruna/gurume) (★14 · MIT) | High — FastMCP + Python SDK + CLI | **Use As-Is** |
| **Yelp Reviews & Discovery** | [`Yelp/yelp-mcp`](https://github.com/Yelp/yelp-mcp) (★30 · Apache-2.0) | Official — requires paid Fusion AI key | **Use As-Is (if paying) / Skip scraping** |
| **Grocery Prices & Nutrition** | [`CupOfOwls/kroger-mcp`](https://github.com/CupOfOwls/kroger-mcp) (★86 · MIT), `flipp` in `printing-press-library`, & [`openfoodfacts/openfoodfacts-python`](https://github.com/openfoodfacts/openfoodfacts-python) (★480 · MIT) | High — official/open APIs | **Use As-Is** |
| **Reddit City-Food Aggregators** | [`jordanburke/reddit-mcp-server`](https://github.com/jordanburke/reddit-mcp-server) (★363 · MIT) + [`ArthurHeitmann/arctic_shift`](https://github.com/ArthurHeitmann/arctic_shift) (★2,024) *(blueprint: [`tonyjhuang/reddit-to-gmap`](https://github.com/tonyjhuang/reddit-to-gmap))* | **Major Ecosystem Gap** | **Build Yourself (high leverage)** |
| **Editorial Lists (Eater / Infatuation / Beli)** | No mature OSS repo exists | **Major Ecosystem Gap** | **Build Lightweight Skill Yourself** |

---

## Top 12 Verified Open-Source Repositories

### 1. Google Maps Scrapers & Official Places MCPs

#### 1. `gosom/google-maps-scraper`
- **GitHub:** https://github.com/gosom/google-maps-scraper | **Stars:** 8,669 | **Last Commit (`main`):** `2026-12-04` (`pushed_at: 2026-12-04`) | **License:** MIT
- **What it does & sources:** Extracts Google Maps restaurant/business listings — names, categories, coordinates, hours, phone numbers, websites, star ratings, review counts, detailed reviews (`-extra-reviews`), and website email lookups (`-email`) to CSV/JSONL/Postgres.
- **Mechanism & anti-bot/ToS fragility:** Compiled Go binary with two modes: **Fast Mode** (HTTP-only search results via `-geo` + `-depth`, no browser needed) and **Default Mode** (headless Playwright opening individual listings for full reviews/details). Scraping Google Maps violates Google Maps ToS at scale and triggers rate limits/CAPTCHAs without throttling or residential proxies, though low-volume local personal queries work reliably.
- **Antigravity readiness:** **Turnkey.** Ships a built-in **local MCP server** (defaults to Fast Mode), a ready-made **`skills/google-maps-scraper`** Agent Skill, CLI, Docker image, Web UI, and REST API.
- **Verdict:** **Use As-Is** — undisputed #1 open-source Google Maps scraper in 2026.

#### 2. `cablate/mcp-google-map`
- **GitHub:** https://github.com/cablate/mcp-google-map | **Stars:** 509 | **Last Commit (`main`):** `2026-10-22` (`pushed_at: 2026-10-22`) | **License:** MIT
- **What it does & sources:** Wraps the official **Google Maps Platform APIs** (Places, Place Details, Routes/Directions, Geocoding, Weather, Air Quality) into 18 read-only agent tools and 3 workflow Skills (place discovery, itinerary/route verification, local visibility).
- **Mechanism & anti-bot/ToS fragility:** Official Google Maps Platform REST APIs via your API key. **Zero anti-bot fragility** and 100% ToS-compliant (subject only to Google Cloud free-tier / per-call Places API billing, and Google Places API's 5-review cap per place).
- **Antigravity readiness:** **Turnkey.** TypeScript npm package (`@cablate/mcp-google-map`) supporting stdio MCP, Streamable HTTP MCP, standalone CLI, and drop-in Agent Skills. Best replacement for the now-archived official `modelcontextprotocol/servers-archived` Google Maps server.
- **Verdict:** **Use As-Is** — pair with `gosom` when you need >5 reviews per restaurant.

---

### 2. Multi-Platform Dining CLIs & Reservation Trackers (Resy / OpenTable / Tock)

> **Anti-Bot & ToS Reality Check (Resy, OpenTable, Tock, SevenRooms):** None of the major US reservation networks offer an open public consumer API. OpenTable sits behind **Akamai Bot Manager** (behavioral/TLS challenges on `/s`, `/r/`, `/dapi/`); Resy (Amex-owned) aggressively rotates header/token checks, returns `412`/`403` on naive scripts, and suspends accounts for aggressive sniping; Tock enforces strict Cloudflare/browser checks. **Practical rule for Antigravity:** Prefer *read-only availability checks* and *deep-link / prepare-mode browser handoffs* where the user confirms the booking themselves. Never run high-frequency auto-snipers against personal accounts or attempt to defeat bot challenges.

#### 3. `mvanhorn/printing-press-library` (`library/food-and-dining/`)
- **GitHub:** https://github.com/mvanhorn/printing-press-library | **Stars:** 2,185 | **Last Commit / Pushed:** `2026-12-07` | **License:** Apache-2.0
- **What it does & sources:** Actively maintained Go monorepo of agent-native CLIs, `SKILL.md` bundles, and `.mcpb` MCP packages. Its `library/food-and-dining/` directory holds **27 food/dining CLIs**, most notably:
  - **`table-reservation-goat`**: Unified search, multi-day availability matrices, cancellation watch, and reservation management across **OpenTable, Tock, and Resy** with a local agent-queryable store.
  - **`flipp`**: Local weekly grocery circulars, coupons, basket comparisons, and unit-price tracking by ZIP/postal code.
  - **`tabelog` & `tablecheck`**: Japan restaurant search, courses/menus, and bounded availability scans (read-only; hands off canonical booking URL).
  - **`open-food-facts`**, plus global delivery CLIs (`wolt`, `swiggy`, `foodpanda`, `ifood`, `rappi`).
- **Mechanism & anti-bot/ToS fragility:** Native Go binaries (`npx -y @mvanhorn/printing-press-library install <name>` or `go install`). `flipp` reads Flipp's unauthenticated public web JSON endpoints into local SQLite (low fragility). `table-reservation-goat` uses `chromehttp` + optional user-attached Chrome CDP (`TRG_ALLOW_BOOK=prepare` stops before clicking confirm) for OpenTable/Tock and token auth for Resy — **medium-to-high fragility** on reservation write paths due to Akamai/Cloudflare/Resy drift and platform ToS.
- **Antigravity readiness:** **Very High.** Every CLI ships structured `--agent` JSON output, a pre-authored `SKILL.md`, and pre-built binaries / `.mcpb` bundles.
- **Verdict:** **Use As-Is** for `flipp`, `tabelog`, and `tablecheck`; **Fork/Wrap as Skill/MCP** (restricted to read-only availability / `prepare` handoff) for `table-reservation-goat`.

#### 4. `omarshahine/restaurant-cli`
- **GitHub:** https://github.com/omarshahine/restaurant-cli | **Stars:** 14 | **Last Commit (`main`):** `2026-12-07` (`pushed_at: 2026-12-07`) | **License:** MIT
- **What it does & sources:** Clean, pluggable TypeScript CLI & agent plugin supporting **Resy**, **OpenTable**, and **Tock** (with a provider registry designed to add SevenRooms). Supports search, availability lookup, listing/canceling reservations, and scheduled drop monitoring.
- **Mechanism & anti-bot/ToS fragility:** Modular `src/providers/{resy,opentable,tock}`. Uses Resy token auth, OpenTable GraphQL availability + optional `patchright` browser automation (and deliberately hands off OpenTable booking via deep-link rather than brittle API checkout). Same Resy/OpenTable ToS & selector-drift risks apply; actively patched (`2026-12-07`).
- **Antigravity readiness:** **High.** Purpose-built for agents: every command supports `--agent` (`--json --compact --no-input`), `--dry-run`, typed exit codes, `restaurant agent-context` JSON manifest, and ships as a Claude Code / OpenClaw plugin.
- **Verdict:** **Fork/Wrap as Skill/MCP** — cleanest standalone MIT TypeScript codebase if you want full control over a personal read-only availability checker without pulling a huge Go monorepo.

---

### 3. Curated Dining Guides, Reviews & International Platforms

#### 5. `ngshiheng/michelin-my-maps`
- **GitHub:** https://github.com/ngshiheng/michelin-my-maps | **Stars:** 62 | **Last Commit (`main`):** `2026-12-02` (`pushed_at: 2026-12-04`) | **License:** MIT
- **What it does & sources:** Historical and current database of **Michelin Guide** restaurants worldwide (2019–Present: 1/2/3 Stars, Bib Gourmand, Green Star, Selected) with lat/lon coordinates, cuisine, price tier, phone, website, and award history.
- **Mechanism & anti-bot/ToS fragility:** Go `gocolly/colly` crawler + automated GitHub Actions pipeline committing refreshed snapshots directly to `data/michelin_my_maps.csv`. **Zero live scraping required** if you simply consume the versioned CSV!
- **Antigravity readiness:** **High (Data Asset).** No built-in MCP/CLI, but loading `data/michelin_my_maps.csv` into SQLite/DuckDB takes <30 lines of Python for an instant offline Michelin lookup skill.
- **Verdict:** **Fork/Wrap as Skill/MCP** — pull the auto-updated CSV periodically instead of ever writing your own Michelin scraper.

#### 6. `narumiruna/gurume`
- **GitHub:** https://github.com/narumiruna/gurume | **Stars:** 14 | **Last Commit (`main`):** `2026-10-29` (`pushed_at: 2026-11-13`) | **License:** MIT
- **What it does & sources:** Full-featured **Tabelog** (Japan's highest-signal dining review site) search and detail extractor — searches by area, 29 stable cuisine genre codes, date, time, and party size, and parses restaurant detail pages into structured reviews, menus, and course pricing.
- **Mechanism & anti-bot/ToS fragility:** Sync/async Python HTML parser against public Tabelog pages (no login/API key needed). Moderate DOM-drift risk if Tabelog changes markup, though Tabelog's HTML has remained relatively stable and the maintainer actively refreshes deps/parsers.
- **Antigravity readiness:** **Turnkey.** Ships a **FastMCP server** with Pydantic-typed inputs/outputs, CLI, TUI, and Python library.
- **Verdict:** **Use As-Is** — immediately useful for Japan travel/dining research.

#### 7. `Yelp/yelp-mcp`
- **GitHub:** https://github.com/Yelp/yelp-mcp | **Stars:** 30 | **Last Commit (`main`):** `2026-11-06` (`pushed_at: 2026-12-04`) | **License:** Apache-2.0
- **What it does & sources:** **Official** Yelp MCP server wrapping **Yelp Fusion AI** — natural-language search, multi-turn conversational refinement (`chat_id`), direct business Q&A grounded in Yelp's live business + review dataset, and request-only conversational reservations.
- **Mechanism & anti-bot/ToS fragility:** Official Yelp Fusion AI API via Python (`uv` / Docker). **Zero anti-bot fragility**, 100% ToS-compliant — *caveat:* requires a commercial Yelp Fusion AI API key (paid tiers; reservations gated behind sales approval) and exposes only a single black-box `yelp_agent` conversational tool rather than bulk raw review extraction. (Note: raw Yelp scraping repos on GitHub are almost universally dead or <10★ because Yelp aggressively enforces DataDome/WAF blocks.)
- **Antigravity readiness:** **Turnkey** (`uv` or Docker stdio MCP).
- **Verdict:** **Use As-Is** (if you want official Yelp intelligence and accept Fusion AI pricing; otherwise rely on Google Maps + Reddit + Michelin).

#### 8. `laurencleek/open_food_map`
- **GitHub:** https://github.com/laurencleek/open_food_map | **Stars:** 62 | **Last Commit (`main`):** `2026-02-10` (`pushed_at: 2026-02-10`) | **License:** MIT
- **What it does & sources:** End-to-end city restaurant discovery pipeline (London, NYC, extensible to any city) that collects Google Maps restaurant data via spatial grid search, models "underrated / hype-adjusted" gems (controlling for review volume vs. raw star inflation), and outputs interactive HTML maps.
- **Mechanism & anti-bot/ToS fragility:** Official Google Maps API grid-tiling + Python analysis pipeline + static HTML map output. Low fragility (API cost scales with grid density).
- **Antigravity readiness:** **Low (Research/App Pipeline).** Not an MCP/CLI tool — designed as a batch city-mapping workflow.
- **Verdict:** **Mine for Architecture** — borrow its spatial grid-tiling collector and review-volume-adjusted scoring math when building a custom city dining ranker.

#### 9. `algo7/TripAdvisor-Review-Scraper`
- **GitHub:** https://github.com/algo7/TripAdvisor-Review-Scraper | **Stars:** 30 | **Last Commit (`main`):** `2026-11-04` (`pushed_at: 2026-12-07`) | **License:** GPL-3.0
- **What it does & sources:** Extracts full review histories from **TripAdvisor** across restaurants, hotels, attractions, and airlines.
- **Mechanism & anti-bot/ToS fragility:** Go HTTP client targeting TripAdvisor's undocumented internal APIs, paired with a Docker container provisioner and rotating proxy pool. **High fragility:** the author's own README explicitly warns that TripAdvisor actively obfuscates its internal API and enforces DataDome/anti-bot walls. Also note **GPL-3.0** copyleft license.
- **Antigravity readiness:** **Low.** CLI/Docker batch scraper, no MCP or agent skill wrapper.
- **Verdict:** **Mine for Architecture** (or run ad-hoc via Docker only when TripAdvisor-specific tourist/international dining reviews are irreplaceable).

---

### 4. Reddit Food / City-Subreddit Discovery

> **Reddit 2026 Access Lockdown Reality Check:** Unauthenticated Reddit public API / `.json` scraping was blocked (`HTTP 403`) in mid-2026, **new public OAuth/API app registrations ended on `2026-10-31`**, **all public RSS feeds were shut down on `2026-11-13`**, and remaining legacy public Data API access ends in **March 2027**. Any Reddit MCP or scraper relying on unauthenticated `redditwarp`/`.json`, RSS feeds, or freshly created OAuth script apps is dead or dying — surviving workflows must use archive backends like **Arctic Shift** plus web-search grounding for breaking threads.

#### 10. `jordanburke/reddit-mcp-server` *(paired with `ArthurHeitmann/arctic_shift` & `tonyjhuang/reddit-to-gmap`)*
- **GitHub:** https://github.com/jordanburke/reddit-mcp-server | **Stars:** 363 | **Last Commit (`main`):** `2026-11-27` (`pushed_at: 2026-11-27`) | **License:** MIT
- **Companion Repos:** [`ArthurHeitmann/arctic_shift`](https://github.com/ArthurHeitmann/arctic_shift) (★2,024 · Last Commit `master`: `2026-11-14` · No License — Pushshift successor offering subreddit dumps and archive API) & [`tonyjhuang/reddit-to-gmap`](https://github.com/tonyjhuang/reddit-to-gmap) (★6 · Go · No License · Last Commit `main`: `2026-09-01` — pipeline blueprint only)
- **What it does & sources:** `jordanburke/reddit-mcp-server` lets agents browse subreddits, search posts, and read comment trees across food/city subreddits (`r/FoodNYC`, `r/FoodLosAngeles`, `r/AskNYC`, `r/sanfrancisco`, `r/TokyoTravel`, etc.) **keyless via its `Arctic Shift` archive fallback** (avoiding Reddit's dead RSS/unauthenticated API endpoints). `reddit-to-gmap` shows the missing dining domain layer: extracting restaurant entities from `r/FoodNYC` threads with Gemini, resolving them via Google Places Text Search, and exporting a map-ready CSV (note: its own Reddit OAuth script setup is unusable for new apps post-`2026-10-31`, so only borrow its Gemini + Google Places extraction pipeline).
- **Mechanism & anti-bot/ToS fragility:** TypeScript npm MCP (`reddit-mcp-server`) routing keyless reads through the `Arctic Shift` archive API (and supporting legacy OAuth tokens only if already held, until March 2027). **Low anti-bot fragility** on the Arctic Shift archive path; trade-off is slight archive lag vs. live threads (fill with web-search grounding for same-week openings).
- **Antigravity readiness:** **Turnkey** TypeScript MCP (`npx reddit-mcp-server`) for raw Reddit thread retrieval, but still lacks restaurant entity extraction, deduplication, dish sentiment aggregation, and recency weighting.
- **Verdict:** **Fork/Wrap as Skill/MCP** — use `jordanburke/reddit-mcp-server` + `ArthurHeitmann/arctic_shift` dumps (plus web search for fresh threads) as the ingestion layer, and build your own lightweight restaurant aggregator on top (see *Real Gaps* below).

---

### 5. Grocery Pricing, Deals & Open Food Data

#### 11. `CupOfOwls/kroger-mcp`
- **GitHub:** https://github.com/CupOfOwls/kroger-mcp | **Stars:** 86 | **Last Commit (`main`):** `2026-10-23` (`pushed_at: 2026-10-23`) | **License:** MIT
- **What it does & sources:** Full grocery lookup, real-time local store pricing/promos, aisle/stock checks, and shopping-cart management across **Kroger** and all Kroger-owned US banners (Ralphs, Fred Meyer, Harris Teeter, King Soopers, Mariano's, QFC, Fry's, Smith's).
- **Mechanism & anti-bot/ToS fragility:** Python FastMCP wrapping the official **Kroger Developer API** (`kroger-api`) with OAuth2 browser auth. **Zero scraping fragility**, 100% ToS-compliant, published on PyPI.
- **Antigravity readiness:** **Turnkey.** Drop-in FastMCP server with comprehensive tool docs.
- **Verdict:** **Use As-Is** (for any Kroger-banner grocery workflow; pair with `flipp` from `printing-press-library` for non-Kroger NYC/regional supermarkets).

#### 12. `openfoodfacts/openfoodfacts-python` *(with `openfoodfacts/open-prices` & `domdomegg/openfoodfacts-mcp`)*
- **GitHub:** https://github.com/openfoodfacts/openfoodfacts-python | **Stars:** 480 | **Last Commit (`develop`):** `2026-12-05` (`pushed_at: 2026-12-06`) | **License:** MIT *(verified in `LICENSE` file; GitHub API returns `NOASSERTION`)*
- **Companion Repos:** [`openfoodfacts/open-prices`](https://github.com/openfoodfacts/open-prices) (★116 · AGPL-3.0 · `2026-12-06`, crowdsourced global grocery price DB) & [`domdomegg/openfoodfacts-mcp`](https://github.com/domdomegg/openfoodfacts-mcp) (★4 · MIT · TS · `2026-11-13`, MCP server)
- **What it does & sources:** Official SDK + open API for the world's largest crowdsourced food database (barcodes, ingredients, allergens, Nutri-Score, NOVA, Eco-Score, bulk JSONL dumps) plus **Open Prices** crowdsourced store/receipt pricing (native `OpenPricesResource` support actively landing in `openfoodfacts-python` PR #592 on `2026-12-07`).
- **Mechanism & anti-bot/ToS fragility:** Official open REST API + bulk dumps; **zero anti-bot fragility**, open data license (ODbL).
- **Antigravity readiness:** **Turnkey** via `domdomegg/openfoodfacts-mcp` (MIT TS MCP) or the official Python SDK.
- **Verdict:** **Use As-Is**.

---

### Notable Niche / Architectural Mentions (Verified, Not Tier-1 Picks)

| Repo | Stars | Last Commit | License | Verdict & Why It's Notable |
|---|---|---|---|---|
| [`chrischall/opentable-mcp`](https://github.com/chrischall/opentable-mcp) | ★2 | `2026-12-05` | MIT | **Mine for Architecture** — v0.3.0-alpha TS MCP that avoids fighting Akamai Bot Manager by relaying OpenTable requests over localhost WebSocket (`@fetchproxy/server`) through the user's own signed-in Chrome tab. Clearest architectural blueprint for Akamai-walled dining sites. |
| [`jinef-john/google-maps-scraper`](https://github.com/jinef-john/google-maps-scraper) | ★102 | `2026-10-22` | **None** | **Mine for Architecture** — pure HTTP (no browser) Python Google Maps place & review scraper with 0-RTT TLS resumption and WAL-mode SQLite review-cursor resume. Do not redistribute (unlicensed). |
| [`Mahanaicoach/google-maps-scraper-kit`](https://github.com/Mahanaicoach/google-maps-scraper-kit) | ★2,759 | `2026-12-04` | AGPL-3.0 | **Skip for Dining (B2B Lead-Gen)** — genuine Python CDP/Playwright engine with `.gemini`/`.claude` skills, but optimized for cold-outreach email/social/ad-pixel scraping under AGPL-3.0 + dual commercial terms (`COMMERCIAL.md`). `gosom` (MIT) is cleaner for restaurants/reviews. |
| [`ProjectBarks/beli-api`](https://github.com/ProjectBarks/beli-api) | ★1 | `2026-07-31` | MIT | **Mine for Architecture (High Risk)** — unofficial 140-op OpenAPI 3.1 SDK (TS/Py/Go) reverse-engineered from **Beli** mobile traffic. Proves Beli has no official API; account credential use risks ban (last commit literally disables GitHub CI login). |
| [`markswendsen-code/mcp-instacart`](https://github.com/markswendsen-code/mcp-instacart) & [`mcp-doordash`](https://github.com/markswendsen-code/mcp-doordash) | ★12 / ★11 | `2026-06-11` / `2026-04-21` | **None** | **Skip (Fragile & Unlicensed)** — `@striderlabs/mcp-*` Playwright browser-automation MCPs for Instacart/DoorDash/UberEats/OpenTable. Missing OSS license, brittle DOM selectors, delivery-platform ToS risk. |
| [`foursquare/foursquare-places-mcp`](https://github.com/foursquare/foursquare-places-mcp) | ★19 | `2025-04-29` | Apache-2.0 | **Fork/Wrap (Stale)** — official Foursquare Places API Python MCP (100M places, tips, hours), untouched since April 2025. |

---

## Dead, Broken & Bait-and-Switch Traps to Avoid

Do **not** waste time installing or forking these high-star repos — every one failed our forensic code/commit audit:

1. **[`omkarcloud/google-maps-scraper`](https://github.com/omkarcloud/google-maps-scraper)** *(★4,028 · `pushed_at: 2026-12-07` · MIT)* — **Skip (Hollowed-Out Bait-and-Switch Trap).**
   - Despite 4K+ stars and commits today, **there is zero source code left in the repository** — the root tree contains only `README.md`, markdown docs, and `screenshots/`. The author gutted the open-source scraper and turned the repo into a marketing funnel for a closed-source desktop download (`omkar.cloud/google-maps-extractor`) and paid RapidAPI/Apify services. Use `gosom/google-maps-scraper` instead.
2. **[`JosephLai241/URS`](https://github.com/JosephLai241/URS)** *(★1,049 · `pushed_at: 2026-07-11` · MIT)* & **[`Hawstein/mcp-server-reddit`](https://github.com/Hawstein/mcp-server-reddit)** *(★187 · `last_commit: 2026-06-10` · MIT)* — **Skip (Sponsor-Zombie & Post-Lockdown Broken Reddit Traps).**
   - `URS` ranks at the top of GitHub for "Universal Reddit Scraper" and looks active in search results, **but core code under `urs/` stopped on `2023-05-06` (merged as `v3.4.0` on `2023-05-08`)**, followed only by May 2023 GIF/Dependabot/CI tweaks (`2023-05-08`–`2023-05-25`), and every 2025–2026 commit is funding/proxy-sponsor README churn (`Swiftproxy`, `Rapidproxy`, `MangoProxy`). It fails to install on Python 3.12+ (`No module named 'distutils'`) and depends on Reddit API registration closed on `2026-10-31`.
   - `Hawstein/mcp-server-reddit` calls unauthenticated `redditwarp.SYNC.Client()` with no OAuth and no archive fallback, making it broken under Reddit's mid/late-2026 lockdown (unauthenticated `.json`/public API returns `HTTP 403`, public RSS was killed `2026-11-13`, and legacy Data API ends March 2027). Use `jordanburke/reddit-mcp-server` + `ArthurHeitmann/arctic_shift` instead.
3. **[`Alkaar/resy-booking-bot`](https://github.com/Alkaar/resy-booking-bot)** *(★495 · `last_commit: 2023-05-15` · No License)* & **[`lgrees/resy-cli`](https://github.com/lgrees/resy-cli)** *(★57 · `last_commit: 2024-02-11` · MIT)* — **Skip (Dead Resy Sniper Traps).**
   - Still the #1 search results for open-source Resy bots, but both broke after Resy tightened auth headers and booking validation (open issues across 2024–2026 report persistent `HTTP 412` failures on the `/book` endpoint). Aggressive automated sniping also carries serious Amex/Resy account-ban risk.
4. **[`modelcontextprotocol/servers-archived`](https://github.com/modelcontextprotocol/servers-archived)** *(★304 · ARCHIVED `2025-05-28`)* & **[`googlemaps/platform-ai`](https://github.com/googlemaps/platform-ai)** *(★104 · ARCHIVED `2026-08-18`)* — **Skip (Deprecated Official MCP Traps).**
   - Many tutorials still recommend `@modelcontextprotocol/server-google-maps` or the `googlemaps/platform-ai` npm package. Both repositories are officially archived (and the `platform-ai` npm package was shut down July 1, 2026 in favor of Google's hosted remote MCP / `googlemaps/agent-skills`). Use `cablate/mcp-google-map` for a live self-hosted Places MCP.
5. **[`ericzakariasson/uber-eats-mcp-server`](https://github.com/ericzakariasson/uber-eats-mcp-server)** *(★242 · `last_commit: 2025-03-02` · No License)* & **[`giuseppegambino/Scraping-TripAdvisor-with-Python-2020`](https://github.com/giuseppegambino/Scraping-TripAdvisor-with-Python-2020)** *(★89 · `last_commit: 2022-07-06` · MIT)* — **Skip (Viral POC & Ancient Selenium Traps).**
   - The 242★ Uber Eats MCP is an abandoned March 2025 demo ("This is a POC...") with no license and stale Playwright flows; the 89★ TripAdvisor scraper hardcodes 2019–2020 Selenium selectors with `time.sleep()` and breaks with `NoSuchElementException`.

---

## Build vs. Borrow Takeaways & Real Gaps Worth Building Yourself

### What to **Borrow Immediately** (Don't Rebuild)
- **Google Maps Places & Reviews:** Use `cablate/mcp-google-map` for clean official-API lookups/routing and `gosom/google-maps-scraper` (built-in MCP/Skill) when you need deep review text or zero-API-key batch pulls.
- **Michelin Guide Data:** Never scrape `guide.michelin.com` yourself — mirror `ngshiheng/michelin-my-maps/data/michelin_my_maps.csv` into local SQLite and refresh weekly.
- **Japan Dining:** Use `narumiruna/gurume` (Tabelog FastMCP) + `tablecheck` from `printing-press-library`.
- **Grocery Baseline:** Use `CupOfOwls/kroger-mcp` + `flipp` (`printing-press-library`) + `openfoodfacts` rather than fighting Walmart/Instacart/DoorDash WAFs.

### The 4 Real Gaps Worth Building Yourself (High-Leverage Antigravity Skills/MCPs)

1. **Multi-Subreddit Food Consensus Aggregator & Entity Resolver *(Biggest Gap on GitHub)***
   - **Why it's a gap:** Aside from a tiny Go script (`tonyjhuang/reddit-to-gmap`, ★6), there is **no maintained, high-quality open-source Reddit food/dining aggregator**. Yet city subreddits (`r/FoodNYC`, `r/FoodLosAngeles`, `r/AskNYC`, `r/TokyoTravel`, `r/Bangkok`) have dramatically higher signal-to-noise than inflated Google/Yelp 4.6★ ratings.
   - **What to build:** A compact Python/SQLite Antigravity skill that ingests historical city-subreddit threads via local **`ArthurHeitmann/arctic_shift`** dumps or **`jordanburke/reddit-mcp-server`** (keyless Arctic Shift fallback — resilient past Reddit's `2026-11-13` RSS shutdown and **March 2027** public Data API cutoff) paired with web-search grounding for brand-new posts, uses an LLM to extract `(restaurant_name, neighborhood, recommended_dishes, sentiment, caveats, post_date)`, resolves canonical `place_id` + coordinates via Google Places API (`cablate/mcp-google-map`), and ranks spots by **recency-weighted unique-user mentions** (borrowing `open_food_map`'s anti-hype normalization).

2. **Cross-Source "Dining Truth" Synthesizer (Michelin + Eater + Infatuation + Reddit + Google Maps)**
   - **Why it's a gap:** Editorial sources (**Eater** city heatmaps/38s, **The Infatuation** reviews/guides, **NYT Top 100**, **Beli** social lists) have essentially **zero** maintained open-source scrapers or MCPs on GitHub. (Notably, Eater exposes clean RSS/article pages, Michelin is already a static CSV via `michelin-my-maps`, and The Infatuation's public Next.js frontend uses documented JSON/GraphQL search patterns — though always verify ToS before automated crawling.)
   - **What to build:** A unified local SQLite/DuckDB **Canonical Restaurant Graph** keyed on Google `place_id` that joins: (a) Michelin status (`michelin-my-maps` CSV), (b) Google rating/review count (`cablate`/`gosom`), (c) Reddit dish-level consensus, and (d) curated editorial RSS/bookmarks — giving Antigravity one-shot filtered queries like *"non-touristy Thai in Queens with >15 recent `r/FoodNYC` mentions and Bib Gourmand or 4.5+ Google rating."*

3. **Menu, Dish-Level Price & Photo Extractor (First-Party Websites + PDFs)**
   - **Why it's a gap:** Delivery-app scrapers (DoorDash/UberEats) are brittle, legally fraught, and show **inflated delivery markups (15–30% above dine-in)**. Meanwhile, almost no open-source repo reliably extracts *actual dine-in menus and dish prices* from restaurant websites, Toast/Square/BentoBox pages, or menu PDFs.
   - **What to build:** A lightweight Antigravity skill combining `gosom`/`cablate` website URLs + structured HTML/PDF/image multimodal menu parsing (using Gemini vision on menu PDFs/photos) cached locally per `place_id`.

4. **ToS-Safe Reservation Watchlist + Human-in-the-Loop Booking Handoff**
   - **Why it's a gap:** Open-source reservation bots are split between dead 2023 snipers (`Alkaar/resy-booking-bot`) and aggressive auto-bookers that risk banning your Resy/OpenTable account.
   - **What to build (or wrap):** Wrap `omarshahine/restaurant-cli` or `table-reservation-goat` strictly in **low-frequency watchlist / read-only availability** mode paired with instant deep-links (`resy.com`, `opentable.com`, `exploretock.com`) or `prepare`-only confirmation so the user completes the final click in their own browser — zero scalper risk, maximum reliability.
