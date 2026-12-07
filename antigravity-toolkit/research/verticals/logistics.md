# Logistics & Planning — Open-Source GitHub Landscape (Build vs. Borrow)

**Research Date:** 2026-12-07  
**Verification Method:** Every GitHub URL, star count, default-branch commit date, push timestamp, archived flag, and license below was verified live via authenticated `gh api` (GitHub REST/GraphQL API) on **2026-12-07**. Where GitHub's SPDX detector returns `NOASSERTION` or `None`, the repository's actual `LICENSE` / `COPYING` / `LICENSES/` files were inspected directly.

---

## Executive Snapshot

| # | Repository | Category | Stars | Last Commit | License | Antigravity Readiness | Verdict |
|---|---|---|---:|---|---|---|---|
| 1 | [`liketrek/TREK`](https://github.com/liketrek/TREK) | All-in-One Trip Planner | 16,194 | 2026-11-28 | AGPL-3.0 | **Native MCP** (410 tools, OAuth 2.1) + Docker | **Use As-Is** |
| 2 | [`seanmorley15/AdventureLog`](https://github.com/seanmorley15/AdventureLog) | Trip Planner & Map Tracker | 3,942 | 2026-11-24 | GPL-3.0 | REST API (API keys), no official MCP yet | **Fork/Wrap as Skill/MCP** |
| 3 | [`Freika/dawarich`](https://github.com/Freika/dawarich) | Location History / Timeline | 11,092 | 2026-11-28 | AGPL-3.0 | **Native read-only MCP** (`/api/v1/mcp`) + REST | **Use As-Is** |
| 4 | [`open-wanderer/wanderer`](https://github.com/open-wanderer/wanderer) | GPX Trail & Outdoor Planner | 4,106 | 2026-12-07 | AGPL-3.0 | Standalone Docker app (PocketBase API) | **Use As-Is** |
| 5 | [`KDE/kitinerary`](https://github.com/KDE/kitinerary) | Booking Email/PDF/Pass Parser | 53 *(mirror)* | 2026-12-07 | LGPL-2.0-or-later *(multi)* | **`kitinerary-extractor` CLI** (stdin → JSON) | **Fork/Wrap as Skill/MCP** |
| 6 | [`motis-project/motis`](https://github.com/motis-project/motis) + [`public-transport/transitous`](https://github.com/public-transport/transitous) | Global Public Transit Routing | 642 / 777 | 2026-12-07 / 2026-12-06 | MIT / Multi-license | Public OpenAPI (`api.transitous.org`) + JS client | **Fork/Wrap as Skill/MCP** |
| 7 | [`VROOM-Project/vroom`](https://github.com/VROOM-Project/vroom) | Multi-Stop Route Optimizer | 1,936 | 2026-11-17 | BSD-2-Clause | CLI / Docker HTTP (`vroom-express`) + JSON | **Fork/Wrap as Skill/MCP** |
| 8 | [`spliit-app/spliit`](https://github.com/spliit-app/spliit) | Group Expense Splitter | 3,110 | 2026-11-13 | MIT | Standalone PWA (hosted `spliit.app` or Docker) | **Use As-Is** |
| 9 | [`lukevella/rallly`](https://github.com/lukevella/rallly) | Group Date/Availability Polls | 5,405 | 2026-12-07 | AGPL-3.0 | Standalone web app (hosted `rallly.co` or Docker) | **Use As-Is** |
| 10 | [`niccokunzmann/open-web-calendar`](https://github.com/niccokunzmann/open-web-calendar) | Multi-ICS Calendar Aggregator | 335 | 2026-11-17 | GPL-2.0 | Python/PyPI/Docker ICS aggregator service | **Use As-Is** |
| 11 | [`cablate/mcp-google-map`](https://github.com/cablate/mcp-google-map) | Google Maps MCP & CLI | 509 | 2026-10-22 | MIT | **Ready MCP** (stdio/HTTP) + JSON CLI + 3 Skills | **Use As-Is** |
| 12 | [`nspady/google-calendar-mcp`](https://github.com/nspady/google-calendar-mcp) | Multi-Account Calendar MCP | 1,224 | 2026-10-29 | MIT | **Ready MCP** (`npx @cocal/google-calendar-mcp`) | **Use As-Is** |

*(Also verified and covered in the Companion Matrix below: [`mapbox/mcp-server`](https://github.com/mapbox/mcp-server) ★377 MIT, [`langmail/caldav-mcp`](https://github.com/langmail/caldav-mcp) ★118 MIT, [`itskovacs/trip`](https://github.com/itskovacs/trip) ★1,975 MIT, [`oss-apps/split-pro`](https://github.com/oss-apps/split-pro) ★1,513 MIT, [`routingpy/routingpy`](https://github.com/routingpy/routingpy) ★351 Apache-2.0, and the fragmented local-event scraper ecosystem.)*

---

## Top 12 Active Repositories (Deep Dive)

### A. Itinerary Builders & Self-Hosted Trip Planners

#### 1. TREK — All-in-One Self-Hosted Trip Planner with Native MCP & Booking Import
- **GitHub URL:** `https://github.com/liketrek/TREK`
- **Stars:** 16,194 | **Last Commit:** 2026-11-28 *(pushed 2026-12-07)* | **License:** AGPL-3.0 | **Archived:** `false`
- **What it does & problem solved:** The most complete open-source TripIt + Wanderlog + Splitwise replacement in late 2026. Handles real-time collaborative day-by-day itineraries, Leaflet/MapLibre/Mapbox maps, 18 reservation types (flights/trains against 4,045 bundled airports for offline timezone resolution), multi-currency group cost splitting (frozen FX rates via Frankfurter, receipt photo parsing, settle-up math), packing lists, Open-Meteo 16-day forecasts, PDF exports, and optional sync with Dawarich and AirTrail. Crucially, its **Booking Import** pipeline ingests EML, PDF, PKPass, HTML, TXT, and confirmation photos via **KItinerary or an LLM** with a human review step before saving.
- **Stack / integration mechanism & setup friction:** NestJS 11 + React 19 + TypeScript + SQLite (default) or PostgreSQL 14–18. Single-container quickstart (`docker run mauriceboe/trek` with an `ENCRYPTION_KEY`) or Docker Compose / Helm; native iOS/Android apps + offline PWA. Features are modular admin-togglable addons (MCP, AI Parsing, Road Trip, Dawarich, AirTrail ship off by default). Medium-low setup friction for self-hosters; note reverse proxies must pass `Mcp-Session-Id` and disable SSE buffering on `/mcp`.
- **Antigravity readiness:** **Outstanding (Native MCP Server + Plugin SDK).** Enabling the MCP addon exposes an OAuth 2.1 (PKCE + dynamic client registration) `/mcp` endpoint with **410 tools, 30 resources, 4 prompts, and 35 granular scopes**, plus `trek-plugin-sdk` for custom MCP tools and providers.
- **Verdict:** **Use As-Is** — Do not rebuild a trip/itinerary/booking backend from scratch if you are willing to run a single Docker container; TREK already unifies itinerary state, KItinerary/LLM parsing, expense splitting, and MCP.

#### 2. AdventureLog — Self-Hosted Travel Tracker & Visual Trip Planner
- **GitHub URL:** `https://github.com/seanmorley15/AdventureLog`
- **Stars:** 3,942 | **Last Commit:** 2026-11-24 *(pushed 2026-12-07)* | **License:** GPL-3.0 | **Archived:** `false`
- **What it does & problem solved:** Privacy-focused self-hosted travel tracker and trip planner (Polarsteps + Wanderlog hybrid). Tracks visited vs. planned countries/regions on 2D/3D MapLibre maps, builds multi-day trip itineraries with lodging/activities/checklists/calendar views, and shines in homelab ecosystems via native integrations with **Immich** (photos), **Strava/Endurain** (GPX activities), and **Wanderer** (trails).
- **Stack / integration mechanism & setup friction:** SvelteKit + Tailwind/DaisyUI + MapLibre GL frontend; Django + Django REST Framework + PostGIS/PostgreSQL backend; OIDC SSO + API keys. Docker Compose deployment (~2 GB RAM on first boot); slightly heavier footprint than TREK's SQLite default due to PostGIS.
- **Antigravity readiness:** **Moderate (REST API only).** Exposes a documented Django REST API with API keys (usable from Python scripts or Apple Shortcuts), but has **no official built-in MCP server** yet (tracked as a community feature request) and lacks built-in email/PDF booking ingestion.
- **Verdict:** **Fork/Wrap as Skill/MCP** — Worth wrapping its REST API only if you already run an Immich/Strava/Wanderer homelab and prioritize travel-memory mapping; for agent-first logistics, `liketrek/TREK` is further ahead.

#### 3. Dawarich — Self-Hosted Google Timeline / Location History with Native MCP
- **GitHub URL:** `https://github.com/Freika/dawarich`
- **Stars:** 11,092 | **Last Commit:** 2026-11-28 *(pushed 2026-12-07)* | **License:** AGPL-3.0 | **Archived:** `false`
- **What it does & problem solved:** Open-source replacement for Google Location History / Google Timeline. Ingests historical Google Takeout exports plus continuous tracking from OwnTracks, Overland, Traccar, GPX, and native iOS/Android apps to detect stays/visits, map travel timelines, and track country/residency stats. While retrospective rather than a forward itinerary builder, it solves personal travel memory ("where did I stay/eat in Tokyo last spring?") and feeds directly into TREK.
- **Stack / integration mechanism & setup friction:** Ruby on Rails + PostgreSQL/PostGIS + Redis + Sidekiq via Docker Compose. Medium setup friction (multi-container Rails + PostGIS + Redis stack) and heavier memory footprint than lightweight Go/Node planners.
- **Antigravity readiness:** **High (Native Read-Only MCP Endpoint).** Ships `/api/v1/mcp` (`app/controllers/api/v1/mcp_controller.rb`) authenticated via API key bearer token, exposing tools (`get_latest_location`, `get_timeline`, `search_visits`) alongside a full `/api/v1/*` REST API.
- **Verdict:** **Use As-Is** — Best-in-class passive location memory layer to plug into Antigravity via `/api/v1/mcp`; pair with a forward planner rather than trying to bend Dawarich into an itinerary editor.

#### 4. Wanderer — Self-Hosted Trail & Outdoor Route Database
- **GitHub URL:** `https://github.com/open-wanderer/wanderer` *(canonical home; `Flomp/wanderer` redirects here)*
- **Stars:** 4,106 | **Last Commit:** 2026-12-07 *(pushed 2026-12-07)* | **License:** AGPL-3.0 | **Archived:** `false`
- **What it does & problem solved:** Self-hosted AllTrails / Komoot alternative for outdoor-heavy trips. Stores, indexes, searches, and plots GPX/GPS hiking, cycling, and road tracks with elevation profiles, difficulty metadata, custom lists, and map routing. Integrates directly into AdventureLog.
- **Stack / integration mechanism & setup friction:** Go + PocketBase + SvelteKit + Meilisearch via Docker Compose (automated setup script generates secrets). Low-medium setup friction (3 containers: web, PocketBase backend, Meilisearch).
- **Antigravity readiness:** **Low-Moderate (Standalone App / PocketBase REST).** No official MCP server; programmatic queries go through PocketBase's standard REST API.
- **Verdict:** **Use As-Is** — Use as a companion outdoor-route vault for hiking/cycling trips rather than rebuilding GPX parsing/elevation visualization. *(Note: if you want a super-minimalist **MIT-licensed** POI/trip planner to fork without AGPL obligations, see [`itskovacs/trip`](https://github.com/itskovacs/trip) ★1,975 MIT or [`rohitkumbhar/surmai`](https://github.com/rohitkumbhar/surmai) ★293 MIT in the Companion Matrix.)*

---

### B. Email & Booking Confirmation Parsers / Extractors

#### 5. KDE KItinerary — Deterministic Offline Reservation & Barcode Extractor
- **GitHub URL:** `https://github.com/KDE/kitinerary` *(official GitHub mirror of canonical `https://invent.kde.org/pim/kitinerary`)*
- **Stars:** 53 *(mirror star count vastly understates adoption; powers KDE Itinerary, KMail, Nextcloud Mail, and TREK)* | **Last Commit:** 2026-12-07 *(pushed 2026-12-07)* | **License:** LGPL-2.0-or-later *(REUSE multi-license: `LGPL-2.0-or-later`, `BSD-2-Clause`, `BSD-3-Clause`, `CC0-1.0`, `ODbL-1.0`; GitHub API reports `NOASSERTION`)* | **Archived:** `false`
- **What it does & problem solved:** The **only mature, actively maintained, offline deterministic booking extractor** in open source. Recursively walks nested document trees (RFC822 `.eml` → attached PDF → embedded image → ticket barcode) to extract Schema.org JSON (`FlightReservation`, `TrainReservation`, `LodgingReservation`, `EventReservation`) with explicit IANA timezones. Natively decodes **IATA BCBP boarding-pass barcodes, UIC 918.3/9, DOSIPAS, ERA FCB/SSB European rail barcodes, VDV eTickets, Apple Wallet `.pkpass`, HTML JSON-LD/microdata, and `.ics`**, backed by **256 vendor-specific JS extractor scripts** (`src/lib/scripts/*.js`) and 249 filter rules — with zero network calls or token spend.
- **Stack / integration mechanism & setup friction:** C++/Qt library with a standalone CLI binary **`kitinerary-extractor`** (reads raw email/PDF/pkpass from `stdin`, emits Schema.org JSON to `stdout`). Medium setup friction on macOS if compiling from source (Qt/KDE deps), but KDE provides **static Linux builds via GitLab CI** and nightly Flatpaks, making a tiny Docker-wrapped CLI runner trivial.
- **Antigravity readiness:** **High once wrapped (CLI → Skill/MCP).** Ideal first stage of a hybrid Antigravity skill: run `kitinerary-extractor` deterministically for zero-hallucination PNRs, flight numbers, and barcodes; only fall back to an LLM structured extractor (e.g., Gemini or [`google/langextract`](https://github.com/google/langextract), ★39,509 Apache-2.0) when `kitinerary` returns empty (boutique hotels, restaurant emails, Airbnb receipts).
- **Verdict:** **Fork/Wrap as Skill/MCP** — Wrap `kitinerary-extractor` (via container/binary) + LLM fallback into a dedicated Antigravity booking-ingestion skill.

---

### C. Multi-Stop Route & Public Transit Optimizers

#### 6. MOTIS & Transitous — Free Global Public Transit Routing Engine & Hosted API
- **GitHub URLs:**
  - Engine: `https://github.com/motis-project/motis` — **Stars:** 642 | **Last Commit:** 2026-12-07 *(pushed 2026-12-07)* | **License:** MIT | **Archived:** `false`
  - Public Service & Feed Registry: `https://github.com/public-transport/transitous` — **Stars:** 777 | **Last Commit:** 2026-12-06 *(pushed 2026-12-06)* | **License:** Multi-license (`CC0-1.0` docs/config + per-feed licenses in `LICENSES/`; GitHub API reports `None`) | **Archived:** `false`
- **What it does & problem solved:** Solves the hardest problem in travel logistics — **cross-border scheduled public transit routing** (trains, metros, buses, ferries, walking/cycling/GBFS bikeshare) with real-time delays/cancellations (`GTFS`, `NeTEx`, `GTFS-RT`, `SIRI`, `OSM`). **Transitous** operates a free, community-maintained, privacy-respecting **global MOTIS instance at `https://api.transitous.org`**, eliminating the massive ops burden of sourcing GTFS feeds and running your own transit router.
- **Stack / integration mechanism & setup friction:** C++ routing engine exposing a clean JSON **REST API with an OpenAPI spec (`openapi.yaml`)** and pre-generated TypeScript/JS client (`@motis-project/motis-client`). **Zero setup friction** when calling `api.transitous.org` (just set a descriptive `User-Agent` and honor Transitous's fair-use Usage Policy); optional Docker self-hosting of `motis` if you need offline/high-QPS regional routing.
- **Antigravity readiness:** **Very High (1-file Skill/MCP wrapper).** Because MOTIS exposes a typed OpenAPI spec and Transitous requires no API key, wrapping `/api/v1/plan` (itineraries), `/api/v1/stoptimes` (departures), and `/api/v1/geocode` into a Python Antigravity skill or lightweight MCP takes under 150 lines.
- **Verdict:** **Fork/Wrap as Skill/MCP** — Wrap `api.transitous.org` directly for free worldwide transit routing instead of paying per-call transit fees or self-hosting OpenTripPlanner.

#### 7. VROOM — Millisecond Multi-Stop Route & Time-Window Optimizer (TSP / VRPTW)
- **GitHub URL:** `https://github.com/VROOM-Project/vroom`
- **Stars:** 1,936 | **Last Commit:** 2026-11-17 *(pushed 2026-12-04)* | **License:** BSD-2-Clause | **Archived:** `false`
- **What it does & problem solved:** Solves Traveling Salesperson (TSP) and Vehicle Routing Problems with **Time Windows (VRPTW)** in milliseconds. For trip and personal logistics, this is the exact combinatorial solver needed to sequence 10–30 sightseeing stops, restaurants, and errands with opening hours, timed museum slots, and start/end hotel anchors into an optimal multi-day schedule — something LLMs routinely hallucinate when guessing geography.
- **Stack / integration mechanism & setup friction:** C++20 CLI binary + official HTTP wrapper (`vroom-express` / `vroom-docker`) accepting pure JSON (including custom precomputed duration matrices!). Low setup friction if you supply a travel-time matrix fetched via [`routingpy/routingpy`](https://github.com/routingpy/routingpy) (★351, Apache-2.0) or Mapbox/Google/OpenRouteService APIs, avoiding any need to self-host road graphs.
- **Antigravity readiness:** **High once wrapped (JSON CLI/HTTP → Skill).** Feed VROOM a JSON payload of stops + opening-hour windows + travel-time matrix, get back an exact ordered itinerary with arrival/waiting times.
- **Verdict:** **Fork/Wrap as Skill/MCP** — Wrap VROOM + a matrix client (`routingpy` or Mapbox Matrix) as a local itinerary-sequencing tool so Antigravity optimizes multi-stop days mathematically rather than by vibes.

---

### D. Group Trip Expense & Availability Planners

#### 8. Spliit — Zero-Account Open-Source Splitwise Alternative
- **GitHub URL:** `https://github.com/spliit-app/spliit`
- **Stars:** 3,110 | **Last Commit:** 2026-11-13 *(pushed 2026-12-03)* | **License:** MIT | **Archived:** `false`
- **What it does & problem solved:** Minimalist, ad-free group trip expense tracker and debt-simplification calculator. Friends join via a single shared URL with **zero account signup**, log expenses with equal/unequal/percentage/share splits, attach receipts, categorize spend, and see minimal reimbursement transfers.
- **Stack / integration mechanism & setup friction:** TypeScript + Next.js + Prisma + PostgreSQL; 1-click Vercel deploy, Docker Compose, or zero-setup official hosted instance (`https://spliit.app`). Very low friction. *(If your trips cross multiple currencies frequently or need Splitwise friend/group import, use [`oss-apps/split-pro`](https://github.com/oss-apps/split-pro) — ★1,513, MIT, commit 2026-12-03 — which adds multi-currency support and receipt storage.)*
- **Antigravity readiness:** **Low-Moderate (Standalone PWA).** No native MCP server; tRPC endpoints can be scripted if you want an agent to post parsed dinner receipts, or skip standalone splitters entirely if already using TREK's built-in multi-currency Costs addon.
- **Verdict:** **Use As-Is** — Use `spliit.app` (or self-hosted `split-pro`) for effortless group settlements; never rebuild expense-splitting math yourself.

#### 9. Rallly — Open-Source Group Scheduling & Trip-Date Polls
- **GitHub URL:** `https://github.com/lukevella/rallly`
- **Stars:** 5,405 | **Last Commit:** 2026-12-07 *(pushed 2026-12-07)* | **License:** AGPL-3.0 | **Archived:** `false`
- **What it does & problem solved:** Leading open-source Doodle alternative for resolving "which weekend can everyone fly to Lisbon?" without 80-message group chat chaos. Clean date/time voting polls, participant comments, and finalized event notifications.
- **Stack / integration mechanism & setup friction:** TypeScript + Next.js + PostgreSQL + Docker Compose, or zero-setup hosted `https://rallly.co`. Low friction. *(For When2Meet-style hourly availability grids with Google Calendar overlay, [`schej-it/timeful`](https://github.com/schej-it/timeful) — ★1,835, AGPL-3.0, commit 2026-11-03 — is the top open-source alternative.)*
- **Antigravity readiness:** **Low (Human-Facing Web App).** No native MCP; best used as a human consensus link generated/tracked outside the agent.
- **Verdict:** **Use As-Is** — Solved problem; borrow via hosted `rallly.co` or Docker.

---

### E. Local Event, Ticket & Calendar Aggregators

#### 10. Open Web Calendar — Multi-ICS Feed Aggregator & Calendar Renderer
- **GitHub URL:** `https://github.com/niccokunzmann/open-web-calendar`
- **Stars:** 335 | **Last Commit:** 2026-11-17 *(pushed 2026-12-05)* | **License:** GPL-2.0 | **Archived:** `false`
- **What it does & problem solved:** Aggregates multiple disparate `.ics` / iCal feeds (city event feeds, Luma/Meetup calendars, trip schedules, shared family/club calendars) into a single timezone-aware, filterable, embeddable web calendar or merged view.
- **Stack / integration mechanism & setup friction:** Python (Flask) on PyPI (`pip install open-web-calendar`) and Docker; stateless URL-parameter configuration makes setup very low friction.
- **Antigravity readiness:** **Moderate (Python/HTTP service + ICS ecosystem).** Pairs cleanly with [`PyCalendar/icalendar`](https://github.com/PyCalendar/icalendar) (★1,198, BSD-2-Clause, commit 2026-12-07) so Antigravity can synthesize custom `.ics` trip/event feeds and render or share them cleanly.
- **Reality check on Local Event & Ticket Scrapers:** Unlike trip planners or routing engines, **there is NO dominant, high-star, actively maintained multi-platform consumer event/ticket scraper on GitHub in late 2026.** Existing open-source repos are small, single-platform, or civic-only: [`eventschedule/eventschedule`](https://github.com/eventschedule/eventschedule) (★108, commit 2026-12-07, AAL) imports JSON-LD/Eventbrite for community hosting; [`judell/community-calendar`](https://github.com/judell/community-calendar) (★20, Apache-2.0, commit 2026-12-07) demonstrates a neat GitHub Actions + AI classification city-calendar pipeline; [`delorenj/mcp-server-ticketmaster`](https://github.com/delorenj/mcp-server-ticketmaster) (★24, MIT, commit 2025-07-01) wraps the official Ticketmaster Discovery API; and [`City-Bureau/city-scrapers`](https://github.com/City-Bureau/city-scrapers) (★381, MIT, commit 2026-11-24) is strictly municipal government meetings (great Scrapy multi-spider blueprint, not concerts/nightlife). See *Real Gaps Worth Building Yourself* below.
- **Verdict:** **Use As-Is** for ICS aggregation/rendering (**Mine for Architecture** alongside `judell/community-calendar` and `City-Bureau/city-scrapers` if building your own multi-venue local event pipeline).

---

### F. Planning & Logistics MCP Servers

#### 11. `cablate/mcp-google-map` — Full-Featured Google Maps MCP, CLI & Agent Skills
- **GitHub URL:** `https://github.com/cablate/mcp-google-map`
- **Stars:** 509 | **Last Commit:** 2026-10-22 *(pushed 2026-10-22)* | **License:** MIT | **Archived:** `false`
- **What it does & problem solved:** The strongest active open-source successor after Anthropic/MCP archived its original `google-maps` server. Exposes **18 read-only tools** (14 atomic + 4 composite workflows) over Google Maps Platform: natural-language/nearby place search, opening hours/ratings/reviews, directions, distance matrices, **multi-stop route optimization (up to 25 stops)**, along-route stops, elevation, timezone, **weather, and air quality** — plus **3 packaged Agent Skills** (including `google-maps-travel-planning`).
- **Stack / integration mechanism & setup friction:** TypeScript / Node.js 22+ (`npx -y @cablate/mcp-google-map`), supporting MCP `stdio`, Streamable HTTP, and a **stateless JSON CLI (`exec`)** for skill-only setups without MCP boilerplate. Includes `doctor` diagnostics and `GOOGLE_MAPS_ENABLED_TOOLS` allowlisting to avoid bloating agent context. Requires a billable `GOOGLE_MAPS_API_KEY`.
- **Antigravity readiness:** **Turnkey (MCP + Standalone CLI + Skills).** Ready to drop directly into Antigravity with zero code changes. *(For lower API cost, **isochrone reachability polygons**, **in-chat interactive map rendering**, and 10+ zero-cost offline Turf.js geometry tools, also check official first-party [`mapbox/mcp-server`](https://github.com/mapbox/mcp-server) — ★377, MIT, commit 2026-12-03, hosted at `https://mcp.mapbox.com/mcp`.)*
- **Verdict:** **Use As-Is** — Best off-the-shelf geospatial/routing MCP for real-world itinerary verification.

#### 12. `nspady/google-calendar-mcp` — Multi-Account Google Calendar MCP Server
- **GitHub URL:** `https://github.com/nspady/google-calendar-mcp`
- **Stars:** 1,224 | **Last Commit:** 2026-10-29 *(pushed 2026-10-29)* | **License:** MIT | **Archived:** `false`
- **What it does & problem solved:** The most mature open-source Google Calendar MCP server (`@cocal/google-calendar-mcp`). Goes well beyond basic CRUD by supporting **simultaneous multi-account queries** (e.g., personal + work Google accounts), **cross-account conflict detection**, `get-freebusy` across external calendars, batch `create-events` (ideal for writing a full multi-day trip itinerary in one call), and selective tool filtering (`--enable-tools` / `ENABLED_TOOLS`) to conserve context tokens.
- **Stack / integration mechanism & setup friction:** TypeScript / Node.js (`npx @cocal/google-calendar-mcp`), `stdio` or HTTP/Docker transport. Medium initial friction: requires creating a Google Cloud OAuth Desktop app JSON (`GOOGLE_OAUTH_CREDENTIALS`) or service account key. *(Note: if you use Antigravity's native Google Workspace plugins, check whether they already cover single-account Calendar needs; reach for `nspady/google-calendar-mcp` for cross-account conflict checking, or [`langmail/caldav-mcp`](https://github.com/langmail/caldav-mcp) — ★118, MIT, commit 2026-12-07 — for Apple iCloud, Nextcloud, and Radicale CalDAV calendars.)*
- **Antigravity readiness:** **Turnkey (Ready MCP Server).**
- **Verdict:** **Use As-Is** — Never write custom Google Calendar OAuth/recurrence/freebusy plumbing yourself.

---

## Verified Companion & Building-Block Matrix

Every repository below was also live-verified on **2026-12-07** and represents a strong specialized runner-up or composable building block:

| Repository | Role | Stars | Last Commit | License | Verdict |
|---|---|---:|---|---|---|
| [`mapbox/mcp-server`](https://github.com/mapbox/mcp-server) | Official Mapbox MCP: isochrones, matrices, route optimization, in-chat maps, offline Turf.js geometry | 377 | 2026-12-03 | MIT | **Use As-Is** |
| [`langmail/caldav-mcp`](https://github.com/langmail/caldav-mcp) | CalDAV MCP server for iCloud (events), Nextcloud, Radicale over stdio/Streamable HTTP | 118 | 2026-12-07 | MIT | **Use As-Is** |
| [`oss-apps/split-pro`](https://github.com/oss-apps/split-pro) | Self-hosted Splitwise alternative with multi-currency, receipt storage & partial Splitwise import | 1,513 | 2026-12-03 | MIT | **Use As-Is** |
| [`itskovacs/trip`](https://github.com/itskovacs/trip) | Minimalist single-container MIT-licensed POI map & trip planner (`ghcr.io/itskovacs/trip:1`) | 1,975 | 2026-10-02 | MIT | **Mine for Architecture** |
| [`rohitkumbhar/surmai`](https://github.com/rohitkumbhar/surmai) | Lightweight PocketBase family trip organizer & offline PWA (MIT) | 293 | 2026-12-07 | MIT | **Mine for Architecture** |
| [`schej-it/timeful`](https://github.com/schej-it/timeful) | Open-source When2Meet-style group availability finder with Google Calendar overlay | 1,835 | 2026-11-03 | AGPL-3.0 | **Use As-Is** |
| [`routingpy/routingpy`](https://github.com/routingpy/routingpy) | Unified Python client for Valhalla, OSRM, OpenRouteService, GraphHopper, Mapbox matrices/isochrones | 351 | 2026-08-18 | Apache-2.0 | **Use As-Is** |
| [`PyCalendar/icalendar`](https://github.com/PyCalendar/icalendar) | Canonical Python `.ics` parser/generator library (formerly `collective/icalendar`) | 1,198 | 2026-12-07 | BSD-2-Clause | **Use As-Is** |
| [`google/langextract`](https://github.com/google/langextract) | Google's Python LLM structured-extraction library — ideal fallback behind `kitinerary` | 39,509 | 2026-12-01 | Apache-2.0 | **Use As-Is** |
| [`eventschedule/eventschedule`](https://github.com/eventschedule/eventschedule) | Self-hosted event calendar & ticketing platform (JSON-LD/Eventbrite/GCal import, ICS export) | 108 | 2026-12-07 | AAL *(GitHub: `NOASSERTION`)* | **Mine for Architecture** |
| [`City-Bureau/city-scrapers`](https://github.com/City-Bureau/city-scrapers) | Multi-spider Scrapy framework for civic public meetings (great multi-venue scraper pattern) | 381 | 2026-11-24 | MIT | **Mine for Architecture** |
| [`judell/community-calendar`](https://github.com/judell/community-calendar) | Serverless GitHub Actions + LLM classification local event aggregator | 20 | 2026-12-07 | Apache-2.0 | **Mine for Architecture** |
| [`delorenj/mcp-server-ticketmaster`](https://github.com/delorenj/mcp-server-ticketmaster) | Thin MCP wrapper over the official Ticketmaster Discovery API | 24 | 2025-07-01 | MIT | **Fork/Wrap as Skill/MCP** |

---

## Dead, Archived & Overkill Traps to Avoid

### Trap 1: Archived Official Reference Google Maps MCP (`modelcontextprotocol/servers-archived`)
- **GitHub URL:** `https://github.com/modelcontextprotocol/servers-archived`
- **Stars:** 304 | **Last Commit:** 2025-05-28 | **License:** MIT | **Archived:** `true`
- **Why it's a trap:** Countless 2025 tutorials and MCP registries still recommend installing `@modelcontextprotocol/server-google-maps` from Anthropic's reference servers. That server was moved into `servers-archived` and officially retired in May 2025 with an explicit **"NO SECURITY GUARANTEES / no bug fixes"** warning and lacks modern Places/Routes v2 capabilities and Streamable HTTP.
- **Use instead:** [`cablate/mcp-google-map`](https://github.com/cablate/mcp-google-map) or [`mapbox/mcp-server`](https://github.com/mapbox/mcp-server).
- **Verdict:** **Skip (Dead/Overkill)**

### Trap 2: Archived "Top-Ranked" Travel/Maps MCPs (`GongRzhe/TRAVEL-PLANNER-MCP-Server` & `googlemaps/platform-ai`)
- **GitHub URLs:**
  - `https://github.com/GongRzhe/TRAVEL-PLANNER-MCP-Server` — **Stars:** 97 | **Last Commit:** 2025-03-12 | **License:** MIT | **Archived:** `true`
  - `https://github.com/googlemaps/platform-ai` — **Stars:** 104 | **Last Commit:** 2026-08-18 | **License:** Apache-2.0 | **Archived:** `true`
- **Why they're traps:**
  - `GongRzhe/TRAVEL-PLANNER-MCP-Server` still ranks near the top of web searches, Glama, and Smithery for "travel planner MCP", but has been frozen and archived since March 2025.
  - `googlemaps/platform-ai` is frequently mistaken for a Google Maps runtime routing MCP — it was actually a *developer documentation RAG* MCP (`gmp-code-assist`) whose npm package was deprecated July 1, 2026 in favor of Google's hosted remote endpoint (`https://mapscodeassist.googleapis.com/mcp`) and is now archived.
- **Verdict:** **Skip (Dead/Overkill)**

### Trap 3: Abandoned Email & Single-Site Event Scrapers (`flight-reservation-emails` & `resident-advisor-events-scraper`)
- **GitHub URLs:**
  - `https://github.com/JohannesBuchner/flight-reservation-emails` — **Stars:** 42 | **Last Commit:** 2018-12-02 | **License:** BSD-2-Clause | **Archived:** `false` *(abandoned)*
  - `https://github.com/djb-gt/resident-advisor-events-scraper` — **Stars:** 30 | **Last Commit:** 2023-04-23 *(pushed 2023-12-29)* | **License:** None | **Archived:** `false` *(abandoned)*
- **Why they're traps:** Both still surface prominently in Google searches for booking parsers and nightlife/event scrapers. `flight-reservation-emails` is an 8-year-old Perl/Python script tied to local `notmuch`/Maildir stores with obsolete airline HTML regexes. Single-site scrapers like `resident-advisor-events-scraper` break silently whenever GraphQL schemas or Cloudflare/anti-bot rules rotate.
- **Use instead:** [`KDE/kitinerary`](https://github.com/KDE/kitinerary) + LLM fallback for bookings; official Discovery APIs + JSON-LD/ICS aggregation for local events.
- **Verdict:** **Skip (Dead/Overkill)**

### Trap 4: Self-Hosting Heavyweight Global Routing Engines for Personal Trips (`OpenTripPlanner` & `Valhalla`)
- **GitHub URLs:**
  - `https://github.com/opentripplanner/OpenTripPlanner` — **Stars:** 2,794 | **Last Commit:** 2026-12-07 | **License:** LGPL-3.0 *(GitHub API: `NOASSERTION`)* | **Archived:** `false`
  - `https://github.com/valhalla/valhalla` — **Stars:** 6,522 | **Last Commit:** 2026-11-29 *(pushed 2026-12-07)* | **License:** MIT *(in `COPYING`; GitHub API: `NOASSERTION`)* | **Archived:** `false`
- **Why it's an OVERKILL trap (not dead — both are world-class, actively maintained infrastructure):** Running `OpenTripPlanner` yourself for personal trip planning requires sourcing, merging, and continuously updating regional GTFS + GTFS-RT transit feeds plus OSM extracts and provisioning **8–32+ GB RAM per metro/country graph**. Running `Valhalla` globally requires tens of gigabytes of tiled OSM road graphs and periodic rebuilds — and Valhalla still doesn't solve scheduled public transit timetables natively.
- **Use instead:** Call `https://api.transitous.org` ([`public-transport/transitous`](https://github.com/public-transport/transitous)) for free global public transit, and use [`mapbox/mcp-server`](https://github.com/mapbox/mcp-server), [`cablate/mcp-google-map`](https://github.com/cablate/mcp-google-map), or [`routingpy/routingpy`](https://github.com/routingpy/routingpy) against hosted APIs for road matrices/isochrones. Only self-host OTP/Valhalla/MOTIS if you have strict offline-only or high-volume commercial requirements.
- **Verdict:** **Skip (Dead/Overkill)** for personal/trip logistics (**Mine for Architecture** only if building a commercial mobility platform)

---

## Build vs. Borrow Takeaways & Real Gaps Worth Building Yourself

### 1. Definitely Borrow (Zero Reason to Build From Scratch)
- **Trip State, Collaborative UI & Offline Mobile:** Self-host **`liketrek/TREK`** (Docker + SQLite) and flip on its built-in **MCP addon** (`/mcp`) + **KItinerary/AI Booking Import** + **Costs**. It already replaces ~80% of what people try to build in custom TripIt/Wanderlog clones.
- **Personal Travel Memory:** Run **`Freika/dawarich`** and connect its native `/api/v1/mcp` endpoint.
- **Geospatial & Calendar MCPs:** Drop in **`cablate/mcp-google-map`**, **`mapbox/mcp-server`**, and **`nspady/google-calendar-mcp`** (plus **`langmail/caldav-mcp`** for iCloud/CalDAV). Always configure tool allowlists (`ENABLED_TOOLS` / `GOOGLE_MAPS_ENABLED_TOOLS`) so 50+ map/calendar tools don't bloat Antigravity's context window.
- **Group Polls & Settlements:** Use hosted **`rallly.co`** / **`spliit.app`** (or self-hosted **`oss-apps/split-pro`** for multi-currency).

### 2. High-Leverage Thin Wrappers to Build as Antigravity Skills / MCPs (1–2 Days Each)
1. **Transitous/MOTIS Global Transit Skill (~150 LOC):** Wrap `https://api.transitous.org`'s OpenAPI spec (`plan`, `stoptimes`, `geocode`) with a compliant `User-Agent`. Gives Antigravity free, real-time, cross-border train/bus/subway routing worldwide — something neither Google Maps (expensive/spotty rail coverage in some regions) nor Mapbox (no scheduled transit) covers cheaply.
2. **Hybrid Booking Extractor Skill (`kitinerary-extractor` → LLM Fallback):** Run `KDE/kitinerary`'s CLI container first on Gmail attachments/EML/PDF/PKPass for deterministic, zero-token extraction of PNRs, seat numbers, and IATA/UIC barcodes; fall back to Gemini or `google/langextract` for non-standard confirmations (restaurants, boutique hotels, Airbnb, tours). Emit unified Schema.org JSON + `.ics` (`PyCalendar/icalendar`).
3. **Constrained Day-Sequencer Skill (`VROOM` + Matrix API):** Pass candidate POIs + opening-hour windows + fixed anchor reservations + a travel-time matrix (`routingpy` or Mapbox Matrix) to `VROOM` so Antigravity generates geographically optimal, time-window-feasible daily plans instead of hallucinating drive/walk times.

### 3. Real Open-Source Gaps Actually Worth Building Yourself
1. **Resilient Multi-Source Local Event & Ticket Discovery Aggregator → `.ics` / MCP:**  
   This is the **single emptiest sub-vertical on GitHub** in late 2026. Ticketmaster, Eventbrite, Luma, Dice, and Resident Advisor aggressively rotate anti-bot/GraphQL layers, leaving only tiny or abandoned single-site scrapers. What actually works — and doesn't exist as a polished open-source repo yet — is a **hybrid city-event pipeline** combining official free-tier APIs (Ticketmaster Discovery), structured `schema.org/Event` JSON-LD extraction from venue pages, RSS/ICS venue feeds, and LLM deduplication/tagging (`judell/community-calendar` pattern), outputting a clean local SQLite DB + subscribable `.ics` (`PyCalendar/icalendar` + `open-web-calendar`) + MCP search tool filtered by your exact trip dates and neighborhood.
2. **Autonomous Inbox-to-Itinerary Drift & Change-Reconciliation Daemon ("True TripIt Automation"):**  
   `KDE/kitinerary` and `TREK` parse *initial* booking files well, but open source still lacks a reliable background watcher that monitors Gmail/IMAP for **schedule changes, flight rebookings, hotel modifications, and cancellations**, diffs them against your canonical itinerary + Google Calendar + shared trip docs, flags conflicts (e.g., "Flight moved 2h later → breaks airport transfer & 7pm dinner"), and applies idempotent updates without creating duplicate calendar events.
3. **Feasibility-Checking Multi-Modal Itinerary Optimizer (Transit Timetables × Opening Hours × Anchors × Buffers):**  
   Open-source tools are siloed: `VROOM`/`Valhalla` optimize road TSP without scheduled train/metro timetables; `MOTIS`/`Transitous` route A→B transit without multi-stop sequencing; `TREK`/`AdventureLog` store plans passively without feasibility checking. A lightweight agentic validator/optimizer that combines **Transitous real-time transit durations + Google Places opening hours + fixed booking anchors + airport/checkin buffer rules + Open-Meteo rain forecasts** to score and repair daily schedules fills a genuine gap no single GitHub repo solves today.
4. **Zero-Signup Group Logistics Coordinator:**  
   Even the best self-hosted tools (`TREK`, `AdventureLog`, `SplitPro`) fail socially when 5 non-technical friends refuse to create accounts. An agentic bridge that syncs messy group chats/polls (`Rallly`) + shared Google Sheets/Calendar holds + read-only public views (`TREK` public share / `open-web-calendar`) + `Spliit` links removes the real-world adoption bottleneck without forcing friends onto self-hosted auth.
