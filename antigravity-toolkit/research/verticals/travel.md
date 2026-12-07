# Open-Source GitHub Landscape: Travel Vertical (Scrapers, Flight/Hotel/Award Trackers, Review Aggregators & Travel MCPs)

**Verified as of:** `2026-12-07`  
**Scope:** Public GitHub repositories for travel site scrapers, cash & award flight/hotel trackers, points/miles search tools, travel review & Reddit thread aggregators, and travel research MCP servers/agents. *(Self-hosted itinerary/trip-organizer apps like AdventureLog are scoped to the Logistics vertical; restaurant-only reservation trackers are scoped to Food.)*

---

## Executive Summary: State of the Travel Vertical (Late 2026)

Three structural shifts define what works vs. what is dead in late 2026:

1. **TLS-Impersonated Internal RPCs Replaced Selenium/Scrapy DOM Scrapers:** Active 2026 scrapers for Google Flights, Google Hotels, and Airbnb almost universally drop Selenium/Scrapy in favor of reverse-engineered internal RPC/GraphQL endpoints over TLS-impersonating HTTP clients (`curl_cffi`, `primp`), keeping headless browsers (Playwright/`chromedp`/`browser-use`) strictly as opt-in fallbacks for WAF-hardened OTAs like Booking.com and World of Hyatt.
2. **Official & Hosted Remote Travel MCPs Eliminated Many DIY Scrapers:** Major travel engines now ship hosted remote MCP endpoints (`https://seats.aero/mcp`, `https://mcp.skiplagged.com/mcp`, `https://mcp.kiwi.com`, `https://mcp.trivago.com/mcp`, `https://mcp.ferryhopper.com/mcp`, `https://letsfg.co/mcp`), causing older third-party scraping wrappers to deprecate. For points/awards, **don't build airline scrapers from scratch** — every major open-source multi-airline award scraper (`lg/awardwiz`, `flightplan-tool/flightplan`) died to Akamai/PerimeterX/Cloudflare; the winning 2026 pattern combines `borski/travel-hacking-toolkit` (48 skills + 7 MCPs + auto-refreshed points/FHR/transfer datasets) with Seats.aero/Rooms.aero APIs or user-session browser extensions.
3. **Reddit's Late-2026 API & RSS Shutdown Broke Legacy Reddit Travel Scrapers:** On **2026-09-30**, Reddit announced the end of public RSS feeds (**killed 2026-11-13**) and its public Data API (**new keys closed 2026-10-31**, full sunset **March 2027**). Furthermore, **no mature, high-star dedicated "Reddit travel aggregator" exists on GitHub** — travel-specific Reddit repos are tiny personal projects, so resilient Reddit travel research requires pairing a post-shutdown reader (e.g., `jordanburke/reddit-mcp-server` with Arctic Shift fallback, or web-search/pasted-thread pipelines) with custom entity-extraction and ranking skills.

---

## Quick-Decision Matrix (Top 12 Strongest Repositories)

| # | Repository | Stars | Last Commit | License | Category / Data Sources | Mechanism | Antigravity Readiness | Verdict |
|---|---|---:|---|---|---|---|---|---|
| 1 | [punitarani/fli](https://github.com/punitarani/fli) | 3,549 | 2026-11-25 | MIT | Google Flights (fares + date grid) | Reverse-engineered RPC + `curl-cffi` | Ready STDIO/HTTP MCP + CLI + Python lib | **Use As-Is** |
| 2 | [AWeirdDev/flights](https://github.com/AWeirdDev/flights) | 2,143 | 2026-11-15 | MIT | Google Flights (`fast-flights` v3) | Base64 protobuf `tfs` + JS data / Playwright | Python library (wrap as CLI/MCP) | **Fork/Wrap as Skill/MCP** |
| 3 | [felipebasurto/viajante](https://github.com/felipebasurto/viajante) | 68 | 2026-11-26 | MIT | Google Flights, Google Hotels, Booking.com, Skiplagged | `curl-cffi` + `selectolax` + opt-in Playwright | Ready MCP (`viajante-mcp`) + CLI + Python | **Use As-Is** |
| 4 | [MikkoParkkola/trvl](https://github.com/MikkoParkkola/trvl) | 99 | 2026-12-07 | PolyForm NC 1.0 | 41 keyless sources: flights, hotels, 23 EU rail/ferry, hacks | Single Go binary + `chromedp` session reuse | Ready MCP (1-tool smart router) + CLI | **Use As-Is** *(personal)* / **Mine for Architecture** |
| 5 | [LetsFG/LetsFG](https://github.com/LetsFG/LetsFG) | 2,327 | 2026-12-04 | MIT *(client)* | Global airlines + wholesale hotels (search + real booking) | Hosted API client (`letsfg.co/mcp`), NOT local scraper | Ready remote/local MCP + CLI + Python/JS SDK | **Use As-Is** *(if hosted booking desired)* |
| 6 | [borski/travel-hacking-toolkit](https://github.com/borski/travel-hacking-toolkit) | 1,094 | 2026-12-07 | MIT | 27 award programs, cash flights/hotels, FHR/THC, transfer bonuses | 48 agent skills + 7 MCP configs + weekly JSON datasets | Drop-in Claude/Codex plugin; easy Antigravity port | **Fork/Wrap as Skill/MCP** |
| 7 | [jcdentonintheflesh/sarif](https://github.com/jcdentonintheflesh/sarif) | 57 | 2026-09-19 | MIT | Award search (Seats.aero), cash comparison, points ledger, visa days | Local desktop/Docker app (JS) | Standalone GUI/Docker monolith | **Mine for Architecture** |
| 8 | [openbnb-org/mcp-server-airbnb](https://github.com/openbnb-org/mcp-server-airbnb) | 573 | 2026-08-06 | MIT | Airbnb listings & property details | Node `fetch` + `cheerio` + `robots.txt` toggle | Ready `npx` STDIO MCP server | **Use As-Is** |
| 9 | [johnbalvin/pyairbnb](https://github.com/johnbalvin/pyairbnb) | 150 | 2026-12-04 | MIT | Airbnb search, calendars, pricing, reviews, host data | Pure-Python `curl_cffi` + `bs4` (no browser) | Clean PyPI library (`pip install pyairbnb`) | **Fork/Wrap as Skill/MCP** |
| 10 | [scrapfly/scrapfly-scrapers](https://github.com/scrapfly/scrapfly-scrapers) | 1,142 | 2026-12-07 | NPOSL-3.0 | Booking, TripAdvisor, Skyscanner, Expedia, Airbnb, Kayak, GFlights | Python recipes using paid Scrapfly SDK (`unblocker=True`) | Reference scripts only (non-profit license) | **Mine for Architecture** |
| 11 | [gosom/google-maps-scraper](https://github.com/gosom/google-maps-scraper) | 8,669 | 2026-12-04 | MIT | Google Maps POIs, hotels, attractions, deep reviews (`-extra-reviews`) | Go + Playwright headless Chromium + Fast HTTP mode | Ready Go binary + MCP server + Agent skill + REST API | **Use As-Is** |
| 12 | [jordanburke/reddit-mcp-server](https://github.com/jordanburke/reddit-mcp-server) | 363 | 2026-11-27 | MIT | Reddit posts, subreddit search, nested comment trees | 3-tier fallback: OAuth (until Mar 2027) → Arctic Shift archive | Ready `npx` MCP server (TypeScript) | **Fork/Wrap as Skill/MCP** |

---

## Detailed Profiles: Top 12 Repositories

### A. Flights & Multi-Source Cash Search

#### 1. `punitarani/fli`
- **GitHub:** https://github.com/punitarani/fli
- **Stats:** `3,549` stars | Last commit: `2026-11-25` | License: `MIT` | Archived: `False`
- **What it does & data sources:** Programmatic Google Flights search covering one-way/round-trip itineraries (`search_flights`) and cheapest-date calendar grids (`search_dates`), with granular filters for stops, airlines, departure/arrival windows, cabin class, and sorting.
- **Mechanism & anti-bot/ToS fragility:** Calls Google Flights' undocumented internal RPC endpoints (`GetShoppingResults`, `GetCalendarGraph`) directly using `curl-cffi` TLS impersonation and `httpx` — zero HTML scraping or browser automation. **Fragility: Medium.** Undocumented Google RPC schemas shift silently; notably, on `2026-12-07` the repo's own automated CI canary opened issue `#287 ("Live canary failing: Google Flights search")`, proving both active monitoring and real break-risk from Google updates. Unofficial Google scraping violates Google's ToS at scale.
- **Antigravity readiness:** **High.** Installs via `pipx install flights` and immediately exposes `fli-mcp` (STDIO), `fli-mcp-http` (Streamable HTTP on port 8000), a CLI, and a typed Python library.
- **Verdict:** **Use As-Is** (best-in-class primary Google Flights MCP/CLI, but always pair with a fallback source like Duffel/Skiplagged/Viajante when Google rotates RPC payloads).

#### 2. `AWeirdDev/flights` (`fast-flights`)
- **GitHub:** https://github.com/AWeirdDev/flights
- **Stats:** `2,143` stars | Last commit: `2026-11-15` | License: `MIT` | Archived: `False`
- **What it does & data sources:** Strongly-typed Python Google Flights query/parser library (`pip install fast-flights`) supporting one-way, round-trip, and multi-city legs, cabin classes, passenger splits, and localized currencies/languages.
- **Mechanism & anti-bot/ToS fragility:** Encodes Google Flights' Base64 Protobuf query parameter (`tfs`) and in v3 parses embedded JavaScript response payloads, with optional local Playwright fallback (`v2.2+`). **Fragility: Medium-High.** Historically more brittle than `fli` during Google frontend/protobuf changes (open issues include reversed infant protobuf codes `#117` and broken third-party Playwright sandbox fallbacks `#109`).
- **Antigravity readiness:** **Medium.** Pure Python library — no native MCP server or CLI bundled (multiple small community wrappers exist, or wrap directly in a 50-line Antigravity skill/script).
- **Verdict:** **Fork/Wrap as Skill/MCP** (valuable secondary Python library / multi-city `tfs` encoder to keep behind `fli` or `saraswatayu/swoop`).

#### 3. `felipebasurto/viajante`
- **GitHub:** https://github.com/felipebasurto/viajante
- **Stats:** `68` stars | Last commit: `2026-11-26` (pushed `2026-11-30`) | License: `MIT` | Archived: `False`
- **What it does & data sources:** Zero-API-key, local-first flight and hotel search covering **Google Flights, Google Hotels, Booking.com**, and opt-in **Skiplagged**. Exposes 22 MCP tools (`search_flights`, `search_dates`, `search_flex`, `search_explore`, `search_hotels`, `search_hotel_rooms`, `get_hotel_details`, etc.).
- **Mechanism & anti-bot/ToS fragility:** Uses plain HTTP with `curl-cffi` + `selectolax` for Google Flights and Google Hotels (no Chromium required), and optional `playwright` (`viajante[browser]`) for WAF-protected Booking.com and `--fetch detail`/`search_explore`. Standout engineering touch: every tool returns an explicit evidence envelope (`status`, `completeness`, `empty_reason`, `retry_after`, `observed_at`) so an LLM never confuses a bot block/timeout with `provider_empty`. **Fragility: Medium** (unofficial endpoints; Booking.com browser path is higher-fragility than Google HTTP path).
- **Antigravity readiness:** **High.** Native CLI (`pip install viajante`), Python API, STDIO/Streamable-HTTP MCP (`uvx --from viajante[mcp] viajante-mcp` or `npx -y @viajante/mcp`), and `.mcpb` bundle.
- **Verdict:** **Use As-Is** (strongest pure-MIT, zero-key, multi-source flight+hotel MCP discovered; its provenance envelope is also worth copying into any custom scraper).

#### 4. `MikkoParkkola/trvl`
- **GitHub:** https://github.com/MikkoParkkola/trvl
- **Stats:** `99` stars | Last commit: `2026-12-07` | License: `PolyForm Noncommercial 1.0.0` (`NOASSERTION` on API; `COMMERCIAL.md` required for commercial use) | Archived: `False`
- **What it does & data sources:** Single Go binary aggregating **41 keyless travel providers**: merged flights (Google Flights, Kiwi, Skiplagged, LCCs, AF/KLM award scan), 13 keyless hotel sources + opt-in Airbnb, **23 European rail/bus/ferry providers** (Swiss timetables, ÖBB, etc.), weather/POIs, and **36 parallel travel-hack detectors** (hidden-city, positioning, split-ticket, stopover, error fares).
- **Mechanism & anti-bot/ToS fragility:** API-first Go HTTP clients for open endpoints, falling back to `chromedp` reusing the user's local browser session for bot-protected providers (a notable privacy/ToS trade-off the README explicitly documents). Runs daily live CI probes (issue `#944` on `2026-12-07` shows active live-probe monitoring). **Fragility: Medium-High** across 41 upstream targets, mitigated by multi-provider merging.
- **Antigravity readiness:** **High.** Single Homebrew/Go binary (`trvl mcp`) speaking MCP `2025-11-25` and `2026-07-28`. Pioneered a **1-tool smart `travel` MCP router** (~412 tokens vs. ~33,500 tokens for 66 individual tools — a 98.8% reduction in `tools/list` context bloat) plus a 57-command JSON CLI.
- **Verdict:** **Use As-Is** *(for personal, noncommercial Antigravity use)* / **Mine for Architecture** *(for commercial projects or to steal the 1-tool MCP router & European multimodal/fare-hack architecture)*.

#### 5. `LetsFG/LetsFG`
- **GitHub:** https://github.com/LetsFG/LetsFG
- **Stats:** `2,327` stars | Last commit: `2026-12-04` | License: `MIT` *(custom copyright header, `NOASSERTION` on API; applies to client SDK/MCP only — backend is proprietary)* | Archived: `False`
- **What it does & data sources:** Agent-native flight and hotel search + **end-to-end real ticket booking** across global airlines and wholesale hotel rates (advertising frequent savings vs. Booking.com), returning total landed trip costs (bags, taxes, cancellation terms).
- **Mechanism & anti-bot/ToS fragility:** **Important architectural reality check:** Despite 2.3k GitHub stars, inspection of `sdk/python/letsfg/local.py` confirms **all airline/hotel connectors run server-side at `letsfg.co`**, not locally. The GitHub repo is an MIT-licensed client SDK, CLI, and MCP bridge (`npx -y letsfg-mcp` or hosted `https://letsfg.co/mcp`) authenticated via OAuth (`letsfg.co/connect`). **Fragility: Low** (vendor absorbs scraping/GDS maintenance), but introduces third-party platform lock-in and requires card setup for actual bookings.
- **Antigravity readiness:** **High.** Drop-in hosted MCP, `npx letsfg-mcp`, Python/JS SDKs, and `SKILL.md` already in repo.
- **Verdict:** **Use As-Is** *(only if you want a managed hosted search/booking connector; do NOT fork expecting local open-source airline scrapers)*.

---

### B. Points, Miles & Award Flight/Hotel Trackers

#### 6. `borski/travel-hacking-toolkit`
- **GitHub:** https://github.com/borski/travel-hacking-toolkit
- **Stats:** `1,094` stars | Last commit: `2026-12-07` | License: `MIT` | Archived: `False`
- **What it does & data sources:** The premier open-source AI travel-hacking kit. Bundles **48 markdown agent skills** (covering Amex Travel, Chase Travel, Bilt, AA, award calendars, sweet spots, cabin codes, positioning, flight/hotel comparison), **7 pre-wired MCP servers** (6 keyless/free-tier: Skiplagged, Kiwi, Trivago, Ferryhopper, `@openbnb/mcp-server-airbnb`, official `https://seats.aero/mcp`; plus optional keyed LiteAPI), optional Duffel/AwardWallet/TripAdvisor/SerpAPI hooks, and **15 weekly GitHub-Actions-refreshed JSON datasets** (`transfer-partners.json`, `transfer-bonuses.json`, `sweet-spots.json`, `points-valuations.json`, `fhr-properties.json`, `thc-properties.json`, `chase-edit-properties.json`, `award-holds.json`, `stopovers.json`, `rtw-awards.json`).
- **Mechanism & anti-bot/ToS fragility:** Orchestrates official/hosted MCPs + API keys (`SEATS_AERO_API_KEY` ~$8/mo Pro for 27 mileage programs, `DUFFEL_API_KEY_LIVE` free search) + static/auto-refreshed structured knowledge files rather than brittle DIY airline scrapers. **Fragility: Low-Medium** (Airbnb MCP is the only local scraper; core award search delegates to Seats.aero's official API/MCP).
- **Antigravity readiness:** **High.** Packaged for Claude Code/Codex/OpenCode (`.claude-plugin`, `.mcp.json`, `AGENTS.md`, `skills/`), meaning its 48 skills, `.mcp.json` remote server list, and weekly JSON datasets translate almost 1-to-1 into Antigravity skills and MCP config.
- **Verdict:** **Fork/Wrap as Skill/MCP** (highest-leverage borrow in the entire Travel vertical — adapt its skills, JSON transfer/FHR/THC/sweet-spot tables, and remote MCP stack directly into Antigravity rather than rebuilding points math from scratch).

#### 7. `jcdentonintheflesh/sarif`
- **GitHub:** https://github.com/jcdentonintheflesh/sarif
- **Stats:** `57` stars | Last commit: `2026-09-19` | License: `MIT` | Archived: `False`
- **What it does & data sources:** Local-first personal travel intelligence app combining award flight search (pulling 30+ loyalty programs via Seats.aero), side-by-side cash vs. points comparison, local credit-card/loyalty point balance tracking, and US/Schengen day-count presence calculators.
- **Mechanism & anti-bot/ToS fragility:** Local macOS `.dmg` or Docker web app consuming external APIs (Seats.aero) with zero cloud account or telemetry. **Fragility: Low** (relies on Seats.aero API rather than scraping airlines directly).
- **Antigravity readiness:** **Low** (standalone GUI/Docker monolith; no MCP or CLI interface).
- **Verdict:** **Mine for Architecture** (excellent reference schema for local-first points portfolio tracking, transfer-partner balance math, and cash-vs-award valuation dashboards).

---

### C. Short-Term Rentals & Multi-OTA Hotel Scrapers

#### 8. `openbnb-org/mcp-server-airbnb`
- **GitHub:** https://github.com/openbnb-org/mcp-server-airbnb
- **Stats:** `573` stars | Last commit: `2026-08-06` | License: `MIT` | Archived: `False`
- **What it does & data sources:** Focused Airbnb MCP server exposing `airbnb_search` (location, dates, guest counts, price bounds, pagination, client-side geocoding / Google Place ID support) and `airbnb_listing_details` (pricing, amenities, highlights, host info, direct booking links).
- **Mechanism & anti-bot/ToS fragility:** Lightweight Node.js `node-fetch` + `cheerio` HTML/embedded-JSON extractor (no headless browser). Enforces `robots.txt` by default unless launched with `--ignore-robots-txt`. **Fragility: Medium.** Airbnb's deferred JSON structure (`niobeClientData`) and bot/rate checks occasionally shift; the authors also promote a hosted commercial version (`openbnb.ai`).
- **Antigravity readiness:** **High.** One-line STDIO MCP config (`npx -y @openbnb/mcp-server-airbnb --ignore-robots-txt`) plus Docker and `.mcpb` bundle.
- **Verdict:** **Use As-Is** (zero-effort Airbnb search layer for Antigravity; already used as the default Airbnb server inside `borski/travel-hacking-toolkit`).

#### 9. `johnbalvin/pyairbnb`
- **GitHub:** https://github.com/johnbalvin/pyairbnb
- **Stats:** `150` stars | Last commit: `2026-12-04` (v2.2.10) | License: `MIT` | Archived: `False`
- **What it does & data sources:** Pure-Python Airbnb data extractor supporting bounding-box search, amenity/free-cancellation filters, dated room pricing, **full availability calendars, guest reviews, and host profiles** — significantly deeper data than `mcp-server-airbnb`.
- **Mechanism & anti-bot/ToS fragility:** Direct HTTP calls to Airbnb's internal endpoints via `curl_cffi` TLS impersonation + `BeautifulSoup4` (zero Selenium/Playwright overhead). **Fragility: Medium.** Requires active maintenance as Airbnb changes pricing/date requirements (the README explicitly tracks recent Airbnb pricing API changes, and commits are frequent through Dec 2026).
- **Antigravity readiness:** **Medium.** Clean typed PyPI library (`pip install pyairbnb`, `py.typed`); needs a thin CLI or FastMCP wrapper to expose to Antigravity.
- **Verdict:** **Fork/Wrap as Skill/MCP** (best open-source Python choice when you need Airbnb calendar sweeps, review text extraction, or price-tracking cron jobs).

#### 10. `scrapfly/scrapfly-scrapers`
- **GitHub:** https://github.com/scrapfly/scrapfly-scrapers
- **Stats:** `1,142` stars | Last commit: `2026-12-07` | License: `NPOSL-3.0` (Non-Profit Open Software License 3.0; `NOASSERTION` on API) | Archived: `False`
- **What it does & data sources:** Continuously maintained monorepo of 80+ domain scrapers including dedicated travel directories: **`airbnb-scraper`, `bookingcom-scraper`, `tripadvisor-scraper`, `skyscanner-scraper`, `expedia-scraper`, `kayak-scraper`, `google-flights-scraper`, and `airfrance-scraper`**.
- **Mechanism & anti-bot/ToS fragility:** Every script intercepts real internal GraphQL/XHR/hidden-JSON payloads (e.g., Booking.com AWS WAF search routes, TripAdvisor DataDome GraphQL queries, Skyscanner PerimeterX XHR responses), **but executes requests through Scrapfly's paid `ScrapflyClient(..., unblocker=True)` API**. **Fragility: High if ported locally without paid proxies/unblockers** (Booking.com AWS WAF, TripAdvisor DataDome, and Skyscanner PerimeterX aggressively block datacenter IPs and basic HTTP clients; TripAdvisor also rotates GraphQL query IDs).
- **Antigravity readiness:** **Low** (reference scripts requiring `$SCRAPFLY_KEY`, plus **NPOSL-3.0 restricts commercial reuse**).
- **Verdict:** **Mine for Architecture** (invaluable up-to-date map of internal OTA JSON/GraphQL endpoints and parsing logic when deciding whether an OTA is feasible to scrape vs. buy via API).

---

### D. Travel Reviews, POIs & Reddit Travel Aggregators

#### 11. `gosom/google-maps-scraper`
- **GitHub:** https://github.com/gosom/google-maps-scraper
- **Stats:** `8,669` stars | Last commit: `2026-12-04` | License: `MIT` | Archived: `False`
- **What it does & data sources:** Battle-tested open-source **Google Maps** extractor pulling hotels, attractions, neighborhoods, coordinates, hours, ratings, star breakdowns, websites, and **deep user reviews (`-extra-reviews`)** to JSON/CSV/Postgres with zero Google Places API key or per-call billing.
- **Mechanism & anti-bot/ToS fragility:** Dual-mode Go engine: full Playwright/Chromium mode for deep reviews & rich fields, plus a high-throughput Fast Mode for basic POI metadata. Supports Docker, distributed crawling, and proxy rotation. **Fragility: Low-Medium** (best-maintained Google Maps scraper on GitHub; high-volume scraping still requires proxies and violates Google Maps ToS).
- **Antigravity readiness:** **High.** Ships with CLI, Web UI, REST API, **local MCP server, AND an agent skill** (`INSTALL_FOR_AGENTS.md` / `AGENTS.md`).
- **Verdict:** **Use As-Is** (the undisputed open-source workhorse for bulk travel POI discovery and hotel/attraction review harvesting).

#### 12. `jordanburke/reddit-mcp-server`
- **GitHub:** https://github.com/jordanburke/reddit-mcp-server
- **Stats:** `363` stars | Last commit: `2026-11-27` | License: `MIT` | Archived: `False`
- **What it does & data sources:** Full-featured Reddit MCP server (search subreddits like `r/travel`, `r/JapanTravel`, `r/awardtravel`, `r/chubbytravel`, browse listings, read nested comment trees, user history).
- **Mechanism & anti-bot/ToS fragility:** Critically updated for **Reddit's 2026-09-30 shutdown announcement** (public RSS feeds died `2026-11-13`; new public API keys halted `2026-10-31`; legacy OAuth Data API dies `March 2027`). Implements an automatic 3-tier reader: (1) existing Reddit OAuth credentials (live data until March 2027), (2) legacy RSS (now dead), and (3) **[ArthurHeitmann/arctic_shift](https://github.com/ArthurHeitmann/arctic_shift)** (`2,024`★, `2026-11-14`) third-party Reddit archive for keyless read-only search/comments. **Fragility: High long-term.** Arctic Shift is volunteer-run with score/freshness lag and itself depends on upstream Reddit access; by Q2 2027, Reddit scraping without commercial licensing or browser/web-search fallback faces severe disruption.
- **Antigravity readiness:** **High** for raw Reddit reading (`npx -y reddit-mcp-server`), **Low** for travel-specific aggregation/ranking (generic Reddit tools only — must wrap with travel sentiment/entity-ranking skills).
- **Verdict:** **Fork/Wrap as Skill/MCP** (best surviving Reddit MCP on GitHub today, but pair with a custom travel-subreddit extraction & Google Maps cross-referencing skill, and plan for web-search/paste fallback after March 2027).

---

## Additional Verified Official/Hosted MCPs & Niche Travel Tools (Quick Reference)

All repositories below were verified via `gh api` on `2026-12-07` and fill specific gaps outside the core 12:

| Repository | Stars | Last Commit | License | What It Covers & Mechanism | Verdict |
|---|---:|---|---|---|---|
| [pab1it0/tripadvisor-mcp](https://github.com/pab1it0/tripadvisor-mcp) | 64 | 2025-03-27 *(pushed 04-13)* | MIT | Official **TripAdvisor Content API** MCP (hotels, attractions, reviews, photos, nearby). Zero anti-bot risk, but requires free/dev API key and TripAdvisor limits review count per call. | **Use As-Is** |
| [ravinahp/flights-mcp](https://github.com/ravinahp/flights-mcp) | 262 | 2025-06-11 | MIT | Official **Duffel GDS API** Python MCP for one-way, round-trip, and multi-city cash flights. Free to search (pay per booking), zero scraping fragility. | **Use As-Is** |
| [ExpediaGroup/expedia-travel-recommendations-mcp](https://github.com/ExpediaGroup/expedia-travel-recommendations-mcp) | 25 | 2025-08-28 *(pushed 2026-03-26)* | Apache-2.0 | Official **Expedia Group** MCP (hotels, flights, activities, cars; `uvx`/Docker, STDIO + streamable HTTP). Requires Expedia API key. | **Use As-Is** *(if partner key available)* |
| [saraswatayu/swoop](https://github.com/saraswatayu/swoop) | 101 | 2026-06-24 | MIT | Production-tested Python Google Flights RPC library (`GetShoppingResults` + `GetBookingResults`) using Rust-backed `primp` TLS impersonation + `protobuf`. Used by Perch for price-drop monitoring. | **Fork/Wrap as Skill/MCP** |
| [AwardTravelFinder/mcp](https://github.com/AwardTravelFinder/mcp) | 19 | 2026-12-04 | MIT *(manifest)* | Thin plugin manifest (`gemini-extension.json` / `.claude-plugin`) pointing to hosted remote MCP (`https://mcp.awardtravelfinder.com/mcp`) covering 27 airlines & 23 award charts. | **Use As-Is** *(hosted connector)* |
| [gondola-ai/gondola-mcp](https://github.com/gondola-ai/gondola-mcp) | 11 | 2026-11-24 | MIT *(wrapper)* | Hosted OAuth 2.1 remote MCP (`https://mcp.gondola.ai/mcp/auth`) with 40 tools comparing **cash vs. award rates across major hotel chains** (Hyatt, Marriott, Hilton, etc.), flights, and cars with CPP valuations. | **Use As-Is** *(hosted connector)* |
| [10/seats-aero-cli](https://github.com/10/seats-aero-cli) | 2 | 2026-11-16 | MIT | Clean Go CLI querying **both `seats.aero` (flights) and `rooms.aero` (Hyatt/hotel awards)** via Seats.aero Pro API key (`seatsaero rooms search --location Tokyo --source hyatt`). | **Fork/Wrap as Skill/MCP** |
| [jiahongc/hyatt-cli](https://github.com/jiahongc/hyatt-cli) | 2 | 2026-09-07 | Apache-2.0 | Go CLI + `hyatt-mcp` for **World of Hyatt** points calendars & room categories; uses `browser-use` headed session to handle Hyatt's HTTP 403 blocks. High fragility, unique niche. | **Mine for Architecture** |
| [kevchentw/awardbuddy](https://github.com/kevchentw/awardbuddy) | 3 | 2026-11-29 | MIT | 100% local browser extension running multi-date/multi-airport award searches across 10 airline & hotel sites (AA, Alaska, Aeroplan, ANA, Cathay, Delta, EVA, Flying Blue, etc.) using your own logged-in browser session. | **Mine for Architecture** |
| [eliasbiondo/reddit-mcp-server](https://github.com/eliasbiondo/reddit-mcp-server) | 168 | 2026-10-24 | MIT | Python (`uvx`) Reddit MCP built on `redd` with optional OAuth; explicitly notes Reddit now returns `HTTP 403 blocked by network security` to many unauthenticated networks. | **Fork/Wrap as Skill/MCP** |
| [jonkoong/travel-planner](https://github.com/jonkoong/travel-planner) | 0 | 2026-12-07 | MIT | Brand-new stdlib-only Python Claude Code plugin showing the emerging **post-API-shutdown Reddit travel pattern**: user pastes Reddit threads → LLM ranks local recommendations by topic → saves to Google Maps lists. | **Mine for Architecture** |

### Brief Note on Cross-Cutting Scraping Dependencies Travel Repos Rely On
Rather than heavy scraping suites, modern 2026 travel scrapers overwhelmingly depend on two lightweight TLS-fingerprint impersonation libraries (both MIT, actively maintained):
- **[lexiforest/curl_cffi](https://github.com/lexiforest/curl_cffi)** (`6,967`★, last commit `2026-12-07`, MIT) — powers `punitarani/fli`, `felipebasurto/viajante`, and `johnbalvin/pyairbnb`.
- **[deedy5/primp](https://github.com/deedy5/primp)** (`642`★, last commit `2026-12-02`, MIT) — Rust-backed HTTP client impersonating Chrome/Safari/Firefox TLS/HTTP2 fingerprints; powers `saraswatayu/swoop`.

---

## Dead, Broken & SEO-Bait Traps to Avoid

Do **not** waste time forking or installing these heavily linked/starred repos:

| Trap Repository | Stars | Last Commit | License | Archived | Why It's a Trap | Verdict |
|---|---:|---|---|---|---|---|
| [lg/awardwiz](https://github.com/lg/awardwiz) | 125 | 2023-08-17 *(pushed 2024-02-03)* | None | **True** | Famous multi-airline award scraper (`Arkalis` engine) frequently cited in old `r/awardtravel` posts. Officially archived after airline anti-bot defenses (Akamai/PerimeterX/Cloudflare) made solo maintenance unsustainable. | **Skip (Dead/Fragile)** |
| [flightplan-tool/flightplan](https://github.com/flightplan-tool/flightplan) | 163 | 2020-02-06 *(pushed 2022-12-09)* | Apache-2.0 | False | Legacy Puppeteer/Headless Chrome Star Alliance/Oneworld award scraper. Unarchived, but 6+ years dead — every airline portal DOM and auth flow has changed. | **Skip (Dead/Fragile)** |
| [digital-engineering/airbnb-scraper](https://github.com/digital-engineering/airbnb-scraper) & [magic890/tripadvisor-scraper](https://github.com/magic890/tripadvisor-scraper) | 212 / 80 | 2022-10-20 / 2023-03-30 | GPL-3.0 / GPL-3.0 | False | Classic **"star-refreshed zombie" traps**: GitHub search shows 2026 `updatedAt` because people keep starring them, masking 3–4 years of zero commits. Scrapy/DOM selectors are completely broken against Airbnb's deferred GraphQL and TripAdvisor's DataDome WAF. | **Skip (Dead/Fragile)** |
| [omkarcloud/google-maps-scraper](https://github.com/omkarcloud/google-maps-scraper), [omkarcloud/tripadvisor-scraper](https://github.com/omkarcloud/tripadvisor-scraper), [ScrapingBee/google-hotels-api](https://github.com/ScrapingBee/google-hotels-api), [oxylabs/how-to-scrape-google-flights](https://github.com/oxylabs/how-to-scrape-google-flights) | 4,028 / 214 / 643 / 2,098 | 2026-12-07 / 09-27 / 04-08 / 12-02 | MIT / MIT / None / None | False | **README-only & Paid-API SEO-Bait Traps:** Despite massive star counts, `ScrapingBee/google-hotels-api` literally contains *only* `README.md`; `omkarcloud/google-maps-scraper` and `omkarcloud/tripadvisor-scraper` contain *zero scraper source code* (only docs, screenshots, and links to OmkarCloud/RapidAPI); and `oxylabs/how-to-scrape-google-flights` is a paid Oxylabs API wrapper, not an independent scraper. | **Skip (Dead/Fragile)** |
| [gavgrego/seats.aero-mcp-server](https://github.com/gavgrego/seats.aero-mcp-server) | 27 | 2026-10-13 | None *(MPL-2.0 badge)* | False | **Officially deprecated** in its own README because Seats.aero launched its first-party remote MCP (`https://seats.aero/mcp`). | **Skip (Dead/Fragile)** |
| [achetronic/reddit-mcp](https://github.com/achetronic/reddit-mcp) & [namanxajmera/mcp-reddit](https://github.com/namanxajmera/mcp-reddit) | 4 / 4 | 2026-06-30 / 2026-06-10 | Apache-2.0 / MIT | True / False | `achetronic/reddit-mcp` is archived; `namanxajmera/mcp-reddit` and all RSS-based Reddit MCPs broke permanently when Reddit killed `.rss` feeds on **2026-11-13**. | **Skip (Dead/Fragile)** |
| [kcelebi/flight-analysis](https://github.com/kcelebi/flight-analysis) *(and Selenium successor [celebi-pkg/flight-analysis](https://github.com/celebi-pkg/flight-analysis))* | 82 / 187 | 2023-04-11 / 2026-04-18 | MIT | False | `kcelebi` is abandoned since 2023; even its maintained fork (`celebi-pkg`) relies on slow, brittle Selenium DOM scraping when `punitarani/fli` and `felipebasurto/viajante` hit Google's RPCs directly in milliseconds. | **Skip (Dead/Fragile)** |

---

## Build vs. Borrow Takeaways & Real Gaps Worth Building Yourself

### 1. What to Borrow Immediately (Do NOT Build From Scratch)
- **Cash Flights & Hotels:** Install **`punitarani/fli`** + **`felipebasurto/viajante`** (or **`MikkoParkkola/trvl`** for personal use with EU rail + fare-hack detectors) + **`openbnb-org/mcp-server-airbnb`**. Add **`ravinahp/flights-mcp`** (free Duffel search) as a zero-scraping reliability backstop when Google Flights RPCs hiccup.
- **Award Flight Search & Loyalty Knowledge:** Do **not** write airline award scrapers (`lg/awardwiz` proved solo maintenance is a losing battle against Akamai/PerimeterX). Borrow **`borski/travel-hacking-toolkit`** — port its MIT-licensed skills and weekly auto-refreshed JSON datasets (`transfer-partners.json`, `transfer-bonuses.json`, `sweet-spots.json`, `fhr-properties.json`, `thc-properties.json`, `chase-edit-properties.json`) into Antigravity, and connect directly to Seats.aero's official MCP (`https://seats.aero/mcp`) and/or `gondola-ai/gondola-mcp` (free OAuth remote MCP for hotel+flight cash-vs-award comparisons).
- **Bulk POI & Hotel Review Extraction:** Borrow **`gosom/google-maps-scraper`** (MIT, built-in MCP + agent skill) for Google Maps reviews and **`pab1it0/tripadvisor-mcp`** for clean official TripAdvisor API lookups.

### 2. Real Gaps Worth Building Yourself (High-Leverage Custom Skills / Thin Tools)
Even in late 2026, five genuine gaps are **not** solved cleanly by any single public GitHub repo:

1. **Multi-Currency Cash-vs-Points Decision Engine Personalized to Your Exact Card Portfolio:**  
   `borski/travel-hacking-toolkit` gives raw JSON datasets and skills, and `gondola-ai/gondola-mcp` is a hosted black box, but there is **no clean open-source local evaluator** that takes a live itinerary (from `fli`/`viajante` + `seats.aero` + `rooms.aero`), applies *your* exact card ecosystem (e.g., Amex MR + Chase UR + Bilt transfer ratios, live transfer bonuses, portal multipliers, FHR/THC/The Edit credits, and one-way vs. round-trip trip-insurance rules), and ranks **Net Effective Cost & Cents-Per-Point (CPP)** deterministically in one pass. **Worth building** as a lightweight Python CLI + Antigravity skill backed by `borski`'s weekly JSON feeds.
2. **Post-API-Shutdown Reddit Travel Consensus Synthesizer (`r/travel`, `r/JapanTravel`, `r/chubbytravel`, `r/awardtravel` → Verified POIs):**  
   There is **no mature open-source Reddit travel review aggregator** on GitHub, and Reddit's Nov 2026 RSS / Mar 2027 API shutdown killed naive scrapers. **Worth building:** a thin Antigravity skill/workflow that (a) discovers top Reddit threads via web search (`site:reddit.com/r/...`) or `jordanburke/reddit-mcp-server` (Arctic Shift), (b) extracts mentioned hotels/neighborhoods/excursions with recency weighting & upvote/comment-consensus scoring (filtering out outdated pre-2024 advice and astroturfing), and (c) cross-verifies each entity against `gosom/google-maps-scraper` or Google Maps Places for live ratings, open status, and coordinates.
3. **Price-Drop & Award-Drop Watchdog with Provenance-Aware Retries:**  
   While `fli`, `viajante`, and `10/seats-aero-cli` handle one-shot searches, almost no lightweight open-source repo pairs **scheduled multi-source fare/hotel/award monitoring** (SQLite history + "price dropped below target OR award space opened in J/F" alerts) with `viajante`-style error provenance (distinguishing `blocked` vs. `provider_empty` so you don't get false "sold out" alerts). **Worth building** as a small local SQLite + cron/automation script wrapping `fli`/`viajante` + `seats-aero-cli`.
4. **Hotel Award Calendar Sweeper (Hyatt / Marriott / Hilton / FHR Cash-vs-Points Matrix):**  
   Airline award search is well-served by Seats.aero, but hotel points availability (especially Hyatt standard-suite/off-peak calendars and Marriott 5th-night-free math vs. Amex FHR/THC perks) remains fragmented across `rooms.aero` (limited coverage), brittle browser tools (`jiahongc/hyatt-cli`), and hosted Gondola. **Worth building** a thin aggregator combining `10/seats-aero-cli` (`rooms.aero`), `viajante` (Google Hotels/Booking cash baseline), and `borski`'s `fhr-properties.json`/`thc-properties.json` to flag high-CPP hotel redemptions automatically.
5. **Unified "Anti-Fragile" Travel MCP Router with Automatic Provider Fallback:**  
   Because Google Flights RPCs (`fli`) break periodically (as seen in `fli` issue `#287` on `2026-12-07`) and Booking/Airbnb scrapers throttle, wrapping 2–3 complementary providers behind a single compact tool interface (borrowing `MikkoParkkola/trvl`'s 1-tool low-token router pattern + `felipebasurto/viajante`'s structured provenance envelope) gives Antigravity resilient travel search without burning 30k+ context tokens on 60+ overlapping MCP tools.
