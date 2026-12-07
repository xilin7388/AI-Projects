# Consumer Product Deep Research — Open-Source GitHub Landscape (Verified 2026-12-07)

> **Verification Basis:** All 30 cited GitHub repositories were verified live via authenticated `gh api` on **2026-12-07** (exact star counts, `pushed_at` & default-branch `head_commit` dates, non-sponsor code-commit audits, `archived` flags, licenses, and source/README inspection).

---

## Executive Summary: The Late-2026 Consumer Product Research Landscape

Building a consumer product deep-research stack in December 2026 looks radically different from even 12 months ago because **three major data walls closed simultaneously**:

1. **Reddit's Late-2026 Public API & RSS Shutdown:** On **2026-09-30**, Reddit announced the end of RSS feeds and its public Data API in favor of its hosted Developer Platform (Devvit). Reddit stopped accepting new public API registrations on **2026-10-31**, ended RSS feeds on **2026-11-13**, begins revoking unregistered legacy keys on **2027-01-12**, and terminates all remaining public Data API access in **March 2027**. Any Reddit scraper or MCP relying on unauthenticated `.json`/RSS or new OAuth signups is already broken for new users.
2. **Amazon's Signed-In Review Wall & Fakespot's Shutdown:** Mozilla shut down **Fakespot** (and Firefox Review Checker) on **2025-07-01**. Simultaneously, Amazon locked full `/product-reviews/` pagination behind customer sign-in—so unauthenticated Amazon scrapers can only extract the **top ~8–10 visible product-page reviews** plus Amazon's `"customers_say"` blurb and rating histogram. As a result, statistical bulk-review fake-review detection on Amazon is effectively dead for open-source scrapers.
3. **The "Sponsor-README Zombie" Epidemic:** Several famous 2020–2024 Reddit/Amazon scrapers still show `2026` commit timestamps on GitHub solely because maintainers merge proxy-vendor sponsor README PRs while their actual scraper code has rotted for 2–6 years.

**Bottom line for Antigravity:** Do **not** build a scraper, YouTube transcript fetcher, stealth crawler, or price-alert daemon from scratch. **90% of the data-acquisition layer is already solved** by MIT/Apache/BSD-licensed MCP servers and skills (`mvanhorn/last30days-skill`, `jordanburke/reddit-mcp-server`, `jkawamoto/mcp-youtube-transcript`, `D4Vinci/Scrapling`, `unclecode/crawl4ai`, `omkarcloud/amazon-scraper`, `jez500/pricebuddy`). The **real gap worth building** is an Antigravity-native synthesis & verification skill that triangulates across sources (Reddit long-term failure modes + YouTube teardown transcripts + Amazon Buy Box/price history) to defeat SEO affiliate spam and post-Fakespot astroturfing.

---

## Quick Comparison Matrix (Top 12 Verified Repositories)

| # | Repository | Stars | Last Push (`pushed_at`) | License | Primary Role & Sources | Antigravity Readiness | Verdict |
|---:|---|---:|---|---|---|---|---|
| 1 | [`mvanhorn/last30days-skill`](https://github.com/mvanhorn/last30days-skill) | 81,882 | 2026-12-07 | MIT | Multi-source social research (Reddit, YouTube, X, TikTok, HN, Web) | **Ready Skill + MCP + Gemini Ext** | **Use As-Is** (or Fork for >30d) |
| 2 | [`assafelovic/gpt-researcher`](https://github.com/assafelovic/gpt-researcher) | 31,093 | 2026-11-28 | Apache-2.0 | Planner-executor deep research agent + hybrid MCP retriever | **High** (Python lib + MCP client) | **Mine for Architecture** |
| 3 | [`LearningCircuit/local-deep-research`](https://github.com/LearningCircuit/local-deep-research) | 9,760 | 2026-12-07 | MIT | Local/encrypted iterative deep research (10+ engines, SearXNG, PubMed) | **Medium** (Docker/Python web app) | **Fork/Wrap as Skill/MCP** |
| 4 | [`bytedance/deer-flow`](https://github.com/bytedance/deer-flow) | 86,230 | 2026-12-07 | MIT | Long-horizon v2 SuperAgent harness (subagents, sandboxes, `SKILL.md`) | **Low** (Competing monolith) | **Mine for Architecture** |
| 5 | [`jordanburke/reddit-mcp-server`](https://github.com/jordanburke/reddit-mcp-server) | 363 | 2026-11-27 | MIT | Keyless Reddit MCP (Arctic Shift archive fallback + optional OAuth) | **Ready MCP** (`npx`) | **Use As-Is** |
| 6 | [`ArthurHeitmann/arctic_shift`](https://github.com/ArthurHeitmann/arctic_shift) | 2,024 | 2026-11-14 | None | Live Pushshift successor: Reddit `.zst` dumps & REST search API | **Medium** (REST API + Python scripts) | **Fork/Wrap as Skill/MCP** |
| 7 | [`jkawamoto/mcp-youtube-transcript`](https://github.com/jkawamoto/mcp-youtube-transcript) | 507 | 2026-12-05 | MIT | YouTube transcript/metadata MCP with chunking & residential proxies | **Ready MCP** (`uvx` / Docker) | **Use As-Is** |
| 8 | [`D4Vinci/Scrapling`](https://github.com/D4Vinci/Scrapling) | 108,431 | 2026-12-07 | BSD-3-Clause | Adaptive stealth scraper (Cloudflare bypass) + native MCP & skill | **Ready MCP + Skill + Py Lib** | **Use As-Is** |
| 9 | [`unclecode/crawl4ai`](https://github.com/unclecode/crawl4ai) | 88,614 | 2026-11-30 | Apache-2.0 | Async LLM-ready Markdown & structured-JSON crawler (local/Cloud) | **High** (Python lib / Docker / Cloud) | **Use As-Is** / **Fork/Wrap** |
| 10 | [`omkarcloud/amazon-scraper`](https://github.com/omkarcloud/amazon-scraper) | 290 | 2026-11-25 | MIT | Self-hosted local 22-endpoint Amazon JSON API (23 marketplaces) | **High** (Local HTTP API / Docker) | **Fork/Wrap as Skill/MCP** |
| 11 | [`dgtlmoon/changedetection.io`](https://github.com/dgtlmoon/changedetection.io) | 36,281 | 2026-12-07 | Apache-2.0 | Any-retailer price/restock monitor with LLM rules & REST API | **Medium** (Self-hosted + REST API) | **Use As-Is** (via REST API) |
| 12 | [`jez500/pricebuddy`](https://github.com/jez500/pricebuddy) | 1,805 | 2026-12-03 | GPL-3.0 | Multi-store price history tracker, fake-sale detector, LLM fallback | **Medium** (Docker + API + CLI) | **Use As-Is** (via API/CLI) |

---

## Deep Dive: Top 12 Recommended Repositories

### Pillar 1: Multi-Source Consumer & Deep Research Agents

#### 1. `mvanhorn/last30days-skill`
- **GitHub:** https://github.com/mvanhorn/last30days-skill
- **Stats:** **81,882 stars** | **Last Commit:** `2026-12-07` (`pushed_at`: `2026-12-07`) | **License:** MIT | **Archived:** No
- **What it does & data sources covered:** The breakout agentic social-research skill of 2026 (*"searches people, not editors"*). Fans out parallel queries across **Reddit (with comments), YouTube (transcripts via `yt-dlp` + YouTube Podcasts added 2026-12-07), Hacker News, X/Twitter, TikTok, Instagram, Threads, Pinterest, Bluesky, Xiaohongshu (RED), Polymarket, GitHub, and web search**, engagement-scores discussions by real user votes/views, and synthesizes a cited Markdown brief. Unrivaled for recent product launches, QC regressions, firmware bugs, recall chatter, and "is the 2026 model actually better than the 2025 version?"
- **Scraping/agent mechanism & fragility:** Python + Rust hybrid skill engine with graceful BYO-key / zero-config degradation: Reddit + HN + GitHub + Polymarket work out-of-the-box with zero config; YouTube uses free local `yt-dlp`; TikTok/IG/Threads/Pinterest/YouTube-comments unlock via `SCRAPECREATORS_API_KEY` (10k free calls, then PAYG) or best-effort `yt-dlp`; X supports browser cookies or X API keys. **Key limitation for consumer research:** its rolling 30-day window intentionally misses multi-year *BuyItForLife* reliability history unless paired with an archive like Arctic Shift.
- **Antigravity readiness:** **Drop-in Ready** — ships a native `skills/last30days/SKILL.md`, an `mcp/` server directory, and `gemini-extension.json` (v4.9.0); installable via `npx skills add mvanhorn/last30days-skill -g`.
- **Verdict:** **Use As-Is** (for fresh consumer buzz, launch issues, and cross-platform social consensus) — and **Fork/Wrap** if you want a custom >30-day lookback mode.

#### 2. `assafelovic/gpt-researcher`
- **GitHub:** https://github.com/assafelovic/gpt-researcher
- **Stats:** **31,093 stars** | **Last Commit:** `2026-11-28` (`pushed_at`: `2026-11-28`) | **License:** Apache-2.0 | **Archived:** No
- **What it does & data sources covered:** Battle-tested planner-and-execution autonomous deep research agent. Decomposes multi-criteria consumer questions (*"Compare top 5 heat-pump dryers on reliability, lint-trap design, and parts availability"*) into sub-questions, retrieves sources across web search (Tavily, DuckDuckGo, SearXNG), local files, and **hybrid MCP servers** (`RETRIEVER=tavily,mcp`), filters noise, and generates long-form cited reports (Markdown/PDF/DOCX).
- **Scraping/agent mechanism & fragility:** Async Python orchestrator supporting swappable scrapers (BeautifulSoup, Playwright, Firecrawl) and any LLM provider. Fragility: on open web search alone, consumer product queries get heavily polluted by affiliate SEO listicles unless you pair `RETRIEVER=tavily,mcp` with Reddit/YouTube MCPs or restrict domains to trusted lab reviewers (RTINGS, Wirecutter, Project Farm, Notebookcheck).
- **Antigravity readiness:** **High** — installable as a clean Python library (`pip install gpt-researcher`) and acts as an MCP client itself (`mcp_configs`), though running its full planner loop inside Antigravity partially duplicates Antigravity's native subagents/swarms.
- **Verdict:** **Mine for Architecture** (steal its planner → parallel retriever → citation-verified writer pipeline, or invoke as a Python backend for standalone PDF buyer guides).

#### 3. `LearningCircuit/local-deep-research`
- **GitHub:** https://github.com/LearningCircuit/local-deep-research
- **Stats:** **9,760 stars** | **Last Commit:** `2026-12-07` (`pushed_at`: `2026-12-07`) | **License:** MIT | **Archived:** No
- **What it does & data sources covered:** Privacy-first, encrypted iterative deep research engine (~95% SimpleQA benchmarked) spanning **10+ search backends** — SearXNG, DuckDuckGo, Brave, Tavily, **PubMed, arXiv**, Wikipedia, and private documents — with full local LLM (Ollama, `llama.cpp`) or cloud LLM support. Particularly valuable for high-stakes consumer categories where **peer-reviewed science matters** (supplements, air purifiers, water filters, skincare ingredients, red-light/medical devices, cookware safety like PFAS/ceramic coatings).
- **Scraping/agent mechanism & fragility:** Self-hosted Python/Docker service with SQLite storage and multi-round iterative query refinement. Eliminates commercial search API lock-in via SearXNG, though self-hosted SearXNG still hits occasional upstream Google/Bing throttling without rate-limit tuning.
- **Antigravity readiness:** **Medium** — primarily a self-hosted web app + Python package/Docker stack rather than a native MCP server; wrap its Python API or local HTTP interface as a skill if needed.
- **Verdict:** **Fork/Wrap as Skill/MCP** (especially for science-backed health/home-goods product due diligence).

#### 4. `bytedance/deer-flow`
- **GitHub:** https://github.com/bytedance/deer-flow
- **Stats:** **86,230 stars** | **Last Commit:** `2026-12-07` (`pushed_at`: `2026-12-07`) | **License:** MIT | **Archived:** No
- **What it does & data sources covered:** ByteDance's ground-up **v2.0 "SuperAgent" harness** (Python 3.12 + Node 22 + LangGraph; original Deep Research v1 lives on `main-1.x`). Orchestrates parallel sub-agents, persistent memory, isolated Docker/Kubernetes sandboxes, MCP tools, and extensible `SKILL.md` skills for multi-minute/multi-hour comparative product & market research, spec-matrix compilation, and structured report verification.
- **Scraping/agent mechanism & fragility:** Relies on plugged-in search/crawl MCPs and sandboxed code execution rather than proprietary scrapers. Heavy operational footprint (Docker/K8s sandboxes + Node/Python gateway) makes it redundant as a runtime inside Antigravity.
- **Antigravity readiness:** **Low (Monolith)** — a competing full-stack agent harness rather than a composable MCP/library.
- **Verdict:** **Mine for Architecture** (study its sub-agent delegation, structured Markdown heading verification, and long-horizon memory patterns; don't run it inside Antigravity).

---

### Pillar 2: Reddit & Long-Term Community Review Mining (`r/BuyItForLife` & Hobbyist Subreddits)

#### 5. `jordanburke/reddit-mcp-server`
- **GitHub:** https://github.com/jordanburke/reddit-mcp-server
- **Stats:** **363 stars** | **Last Commit:** `2026-11-27` (`pushed_at`: `2026-11-27`) | **License:** MIT | **Archived:** No
- **What it does & data sources covered:** TypeScript MCP server for browsing subreddits (`r/BuyItForLife`, `r/espresso`, `r/headphones`, `r/homeautomation`, etc.), searching posts, inspecting nested comment trees, and checking user history. **Why it beats higher-star Reddit MCPs in Dec 2026:** explicitly re-architected around Reddit's late-2026 API shutdown with a **3-tier fallback** — pre-approved OAuth API (until March 2027) → RSS (ended 2026-11-13) → **keyless Arctic Shift archive** (works today with zero credentials and explicitly flags score/comment lag).
- **Scraping/agent mechanism & fragility:** Runs via `npx reddit-mcp-server` (`stdio`/HTTP). In keyless mode (required for all new users since Reddit closed new API registrations on 2026-10-31), subreddit listings fall back to Arctic Shift's archive. **March 2027 cliff:** because Arctic Shift collects upstream via Reddit's API, new posts may pause after March 2027, though multi-year historical product reviews remain fully searchable.
- **Antigravity readiness:** **Ready MCP** (`npx reddit-mcp-server`, zero-config keyless mode).
- **Verdict:** **Use As-Is** (currently the best keyless Reddit MCP for Antigravity; see Traps section for why `karanb192/reddit-mcp-buddy` no longer works for new users).

#### 6. `ArthurHeitmann/arctic_shift`
- **GitHub:** https://github.com/ArthurHeitmann/arctic_shift
- **Stats:** **2,024 stars** | **Last Commit:** `2026-11-14` (`pushed_at`: `2026-11-14`) | **License:** None (unlicensed research archive) | **Archived:** No
- **What it does & data sources covered:** The active community successor to dead Pushshift. Publishes monthly Zstandard-compressed (`.zst`) Reddit submission & comment dumps (updated through `2026-10` as of Nov 2026), a free REST search API, a web subreddit download tool (`arctic-shift.photon-reddit.com/download-tool`), and Python streaming scripts (`scripts/processFiles.py`). Ideal for pulling **3-to-5-year owner reliability histories** across high-signal product subreddits (`r/BuyItForLife`, `r/Appliances`, `r/Coffee`, `r/GoodyearWelt`, `r/Mattress`, `r/VacuumCleaners`).
- **Scraping/agent mechanism & fragility:** Single-maintainer volunteer archive with no uptime SLA; upstream collection relies on Reddit's Data API (vulnerable to Reddit's March 2027 cutoff). **Huge strategic upside:** downloading local `.zst` dumps for your favorite 15–20 product subreddits into local DuckDB/SQLite makes your durability corpus **100% immune** to future Reddit shutdowns or rate limits.
- **Antigravity readiness:** **Medium** — REST API + Python `.zst` processing scripts; trivial to wrap as a local Antigravity skill/MCP.
- **Verdict:** **Fork/Wrap as Skill/MCP** (the definitive data source for multi-year failure-rate & BIFL research that 30-day tools miss).
- *Architectural runner-up:* [`ksanjeev284/reddit-universal-scraper`](https://github.com/ksanjeev284/reddit-universal-scraper) (**629 stars**, pushed `2026-10-22`, MIT) — actively pivoted in Oct 2026 to a **free browser-page collector extension + TLS warmup** (plus Streamlit UI/Parquet/REST API). Too heavy as a monolith, but **worth mining for architecture** as a post-March 2027 live-Reddit capture fallback.

---

### Pillar 3: YouTube Product Review & Teardown Transcript Extraction

#### 7. `jkawamoto/mcp-youtube-transcript`
- **GitHub:** https://github.com/jkawamoto/mcp-youtube-transcript
- **Stats:** **507 stars** | **Last Commit:** `2026-12-05` (`pushed_at`: `2026-12-05`) | **License:** MIT | **Archived:** No
- **What it does & data sources covered:** Purpose-built Python MCP server (listed on Docker Hub's official MCP catalog) exposing `get_transcript`, `get_timed_transcript`, `get_available_languages`, and `get_video_info`. Turns long-form YouTube product reviews and teardown benchmarks (Project Farm, Gamers Nexus, James Hoffmann, RTINGS, MKBHD, OutdoorGearLab) into searchable, timestamp-cited text inside Antigravity.
- **Scraping/agent mechanism & fragility:** Wraps [`jdepoix/youtube-transcript-api`](https://github.com/jdepoix/youtube-transcript-api) (**8,690 stars**, pushed `2026-12-03`, MIT) with **automatic 50,000-character chunking/pagination** (essential for 45-minute shootout videos) and **built-in residential proxy support (Webshare, ScrapingAnt, HTTP/HTTPS)** to defeat YouTube's aggressive cloud/datacenter IP blocks. Fragility: fails on videos with disabled captions (needs [`yt-dlp/yt-dlp`](https://github.com/yt-dlp/yt-dlp) [213,665 stars, pushed `2026-12-06`, Unlicense] + local Whisper fallback) and does not search YouTube itself.
- **Antigravity readiness:** **Ready MCP** — one-line `uvx --from git+https://github.com/jkawamoto/mcp-youtube-transcript mcp-youtube-transcript` (`stdio`) or Docker container.
- **Verdict:** **Use As-Is** *(Top TypeScript alternative: [`kimtaeyoon83/mcp-server-youtube-transcript`](https://github.com/kimtaeyoon83/mcp-server-youtube-transcript) — **611 stars**, pushed `2026-11-21`, MIT, which recently added an optional Apify fallback when YouTube blocks your IP).*

---

### Pillar 4: Stealth & Adaptive Scraping Foundations (Retailers, Specialist Forums, Lab Reviews)

#### 8. `D4Vinci/Scrapling`
- **GitHub:** https://github.com/D4Vinci/Scrapling
- **Stats:** **108,431 stars** | **Last Commit:** `2026-12-07` (`pushed_at`: `2026-12-07`) | **License:** BSD-3-Clause | **Archived:** No
- **What it does & data sources covered:** Modern adaptive Python scraping framework (v0.5.3) with a **built-in MCP server (`server.json` / `uvx scrapling`)** and an `agent-skill/` directory. Built specifically to extract live specs, pricing, stock, and user threads from anti-bot-hardened retail sites and specialty forums (Head-Fi, Home-Barista, AVSForum, BikeForums, Best Buy, REI, Sephora) where plain `curl`/BeautifulSoup get 403'd.
- **Scraping/agent mechanism & fragility:** Multi-tier fetchers ranging from fast TLS-impersonated stealth HTTP to real stealth browser sessions with **Cloudflare Turnstile bypass**, paired with an **adaptive selector engine** that automatically relocates DOM elements after site redesigns. Fragility: real-browser stealth consumes significant CPU/RAM, and high-frequency retail scraping still requires residential proxies to avoid IP throttling.
- **Antigravity readiness:** **Ready MCP + Agent Skill + Python Lib** (`uvx scrapling`, `agent-skill/`, PyPI & Docker).
- **Verdict:** **Use As-Is** (the strongest single open-source stealth scraping MCP to plug into Antigravity for specialist forums and stubborn retail sites).

#### 9. `unclecode/crawl4ai`
- **GitHub:** https://github.com/unclecode/crawl4ai
- **Stats:** **88,614 stars** | **Last Commit:** `2026-11-23` (`pushed_at`: `2026-11-30`) | **License:** Apache-2.0 | **Archived:** No
- **What it does & data sources covered:** Async web crawler & LLM-ready Markdown / structured-JSON extraction engine (Apache-2.0 self-hosted Python/Docker core, plus optional Crawl4AI Cloud offering 1,000 free monthly credits with managed proxies). Shines at ingesting **deep editorial & lab test reviews** (RTINGS, Wirecutter, Notebookcheck, OutdoorGearLab, Tom's Hardware, manufacturer spec sheets/manuals) while stripping navigation, ads, and affiliate-link clutter before tokens hit your LLM context window.
- **Scraping/agent mechanism & fragility:** Headless async Playwright Chromium + BM25/pruning content filters + CSS/LLM schema extraction. Less tailored for hardcore Cloudflare/e-commerce WAF evasion locally than Scrapling (unless using Crawl4AI Cloud), and community MCP wrappers live outside the core repo.
- **Antigravity readiness:** **High** — clean Python library, Docker container, or hosted Cloud API; easy to wrap as a thin Antigravity skill/CLI.
- **Verdict:** **Use As-Is** / **Fork/Wrap as Skill/MCP** *(Commercial/AGPL alternative if you want search + crawl + managed proxies behind one ready MCP key: [`firecrawl/firecrawl`](https://github.com/firecrawl/firecrawl) [217,964 stars, pushed `2026-12-07`, AGPL-3.0] + [`firecrawl/firecrawl-mcp-server`](https://github.com/firecrawl/firecrawl-mcp-server) [8,016 stars, pushed `2026-12-07`, MIT]).*

---

### Pillar 5: E-Commerce / Amazon Scraping & Self-Hosted Price-History / Deal Trackers

#### 10. `omkarcloud/amazon-scraper`
- **GitHub:** https://github.com/omkarcloud/amazon-scraper
- **Stats:** **290 stars** | **Last Commit:** `2026-11-25` (`pushed_at`: `2026-11-25`) | **License:** MIT | **Archived:** No
- **What it does & data sources covered:** One of the very few **genuinely self-hosted, MIT-licensed, actively maintained** Amazon scrapers left in late 2026 (not a paid SaaS teaser). Spins up a local REST API (`http://localhost:8000`) with **22 JSON endpoints across 23 Amazon marketplaces**: product details, live price & list price, Buy Box seller & FBA status, stock, `bought_past_month`, Best Sellers Rank, rating histogram (`5_star`..`1_star`), Amazon's AI `"customers_say"` summary, top product-page reviews, variations, offers, deals, seller feedback, search, and search-by-image.
- **Scraping/agent mechanism & fragility:** Lightweight Python stack (Bottle + Cheroot + `curl_cffi` Chrome TLS impersonation + BeautifulSoup4/lxml + rotating `identity_pool.py` + optional proxy in `egress.py`). **Verified code-level limitation (`amazon/products.py`):** Amazon blocks unauthenticated pagination on `/product-reviews/`, so `/products/reviews` explicitly returns **only the top ~8–10 visible product-page reviews** plus `"customers_say"`, with the source code noting *"full review pagination requires a signed-in customer."* Burst traffic from a single IP will also trigger Amazon 502/CAPTCHA blocks without a proxy.
- **Antigravity readiness:** **High** — Docker Compose / `python run.py` exposes clean local JSON endpoints; ~40 lines of Python/TS turns it into an Antigravity MCP or skill.
- **Verdict:** **Fork/Wrap as Skill/MCP** (best self-hosted MIT Amazon metadata/price/top-review extractor today — just treat it as a price/spec/histogram lookup tool, not a bulk review miner).

#### 11. `dgtlmoon/changedetection.io`
- **GitHub:** https://github.com/dgtlmoon/changedetection.io
- **Stats:** **36,281 stars** | **Last Commit:** `2026-12-06` (`pushed_at`: `2026-12-07`) | **License:** Apache-2.0 | **Archived:** No
- **What it does & data sources covered:** The gold-standard self-hosted web-change, **price-drop, and restock monitor** covering **any retailer website** (Amazon, Best Buy, Costco, B&H, niche direct-to-consumer brands, refurb outlets). In 2026 it includes native **AI change-detection rules** (*"notify me only when price drops below $50"*, *"alert when back in stock"*) and **AI plain-language change summaries** powered by Gemini Flash, OpenAI, Anthropic, or Ollama, plus JSON-LD/structured price parsing and Discord/Slack/Telegram/Email/Webhook alerts.
- **Scraping/agent mechanism & fragility:** Python/Docker daemon supporting both lightweight HTTP checks and Playwright/stealth browser backends (e.g., SockPuppetBrowser/CloakBrowser) for JS-rendered or Cloudflare-protected retailer pages. Fragility: aggressive polling on Amazon/Target from a home IP can still trigger bot challenges unless paired with sensible intervals or proxies.
- **Antigravity readiness:** **Medium** — self-hosted Docker daemon with a clean REST API (`POST /api/v1/watch`) that an Antigravity skill/MCP can register product watches against after a research session finishes.
- **Verdict:** **Use As-Is** (run via Docker and wire an Antigravity skill to its REST API for post-research price-drop & restock alerts).

#### 12. `jez500/pricebuddy`
- **GitHub:** https://github.com/jez500/pricebuddy
- **Stats:** **1,805 stars** | **Last Commit:** `2026-12-03` (`pushed_at`: `2026-12-03`) | **License:** GPL-3.0 | **Archived:** No
- **What it does & data sources covered:** Purpose-built self-hosted **multi-store product price-history & comparison app** designed specifically to detect fake inflated "MSRP sales" and track true historical lows across arbitrary retailers. Features price-history charts, cross-store listing comparison, unit-pricing normalization, stock tracking, a Chrome companion extension, notifications (Discord, Telegram, ntfy, Apprise, Email), a REST API, and a companion CLI.
- **Scraping/agent mechanism & fragility:** PHP (Laravel/Filament) Docker stack with structured schema/CSS scraping PLUS **optional LLM-assisted scraping fallback** (Gemini, Claude, OpenAI, Ollama) when an awkward retailer page breaks standard CSS selectors. Fragility: tracks price history **only from the moment you start watching** (unlike Keepa/CamelCamelCamel's pre-existing multi-year Amazon history), and heavy JS/WAF retailers still require headless/browser configuration.
- **Antigravity readiness:** **Medium** — Docker self-hosted app with REST API and companion CLI; easy for Antigravity to query historical tracked prices or add shortlisted products automatically.
- **Verdict:** **Use As-Is** (choose **PriceBuddy** if you want dedicated multi-store price charts & fake-sale history; choose **changedetection.io** if you want general restock/page-diff monitoring with plain-English LLM alert rules).

---

## Dead, Broken & Zombie Traps to Avoid

Do **not** waste time forking or wrapping these high-ranking repos — all were audited via `gh api` commit logs and READMEs on **2026-12-07**:

### Trap 1: Dead Pushshift Wrappers (`dmarx/psaw` & `mattpodolak/pmaw`)
- **Repos:** [`dmarx/psaw`](https://github.com/dmarx/psaw) (**362 stars**, **Archived**, `pushed_at`: `2023-02-17`, BSD-2-Clause) & [`mattpodolak/pmaw`](https://github.com/mattpodolak/pmaw) (**221 stars**, unarchived zombie, `pushed_at`: `2023-04-05`, MIT).
- **Why it's a trap:** Countless older Reddit product-research tutorials and LLM training snippets still import `psaw` or `pmaw`. Reddit revoked Pushshift's public firehose in 2023 and restricted it strictly to approved moderators; both wrappers fail completely.
- **Verdict:** **Skip (Dead/Fragile)** — use `ArthurHeitmann/arctic_shift` or `jordanburke/reddit-mcp-server`.

### Trap 2: "Sponsor-README Zombie" Scrapers & The Reddit Nov 2026 API/RSS Cliff
- **Repos:**
  - [`JosephLai241/URS`](https://github.com/JosephLai241/URS) (**1,049 stars**, `pushed_at`: `2026-07-11`, MIT) — looks active in GitHub search, **but its last real code commit was `2023-05-08` (v3.4.0)**; every 2025–2026 commit is a README proxy-sponsor edit (`Swiftproxy`, `Rapidproxy`, `MangoProxy`). Built on PRAW + dead Pushshift.
  - [`tducret/amazon-scraper-python`](https://github.com/tducret/amazon-scraper-python) (**879 stars**, `pushed_at`: `2026-11-23`, MIT) — **last real code commit was `2020-10-13`**; its Oct/Nov 2026 commits are solely adding and reverting a `RapidProxy` README sponsor banner!
  - [`datavorous/yars`](https://github.com/datavorous/yars) (**247 stars**, `pushed_at`: `2026-08-03`, MIT) — **last real code commit was `2024-11-16`**; Aug 2026 commits are pure `sponsorship` / README edits, and unauthenticated Reddit `.json` endpoints now routinely 403/429.
  - [`drawrowfly/amazon-product-api`](https://github.com/drawrowfly/amazon-product-api) (**783 stars**, `pushed_at`: `2024-07-05`, default-branch `head_commit`: `2022-11-13`, No license) — classic dead Amazon HTML scraper that silently returns empty results or 503s against modern Amazon markup/WAF.
  - **Special Caveat — [`karanb192/reddit-mcp-buddy`](https://github.com/karanb192/reddit-mcp-buddy)** (**924 stars**, `pushed_at`: `2026-12-06`, MIT): Despite being the #1 starred Reddit MCP and actively maintained, its own README prominently warns that because Reddit stopped approving new public API keys on **2026-10-31** and ended RSS feeds on **2026-11-13**, **new users without pre-approved legacy OAuth credentials cannot use any Reddit tool in it**, and remaining legacy keys shut down in **March 2027**.
- **Verdict:** **Skip (Dead/Fragile)** for all five (unless you already hold grandfathered Reddit OAuth credentials for `reddit-mcp-buddy` until March 2027).

### Trap 3: Archived Deep Research Hype Repo (`langchain-ai/open_deep_research`)
- **Repo:** [`langchain-ai/open_deep_research`](https://github.com/langchain-ai/open_deep_research) (**12,677 stars**, **Archived: `True`**, `pushed_at`: `2026-08-10`, MIT).
- **Why it's a trap:** Still recommended in many 2025–2026 "top deep research repos" roundups, but its 2026 commits were purely automated Dependabot bumps before LangChain archived it read-only.
- **Verdict:** **Skip (Dead/Fragile)** — use `mvanhorn/last30days-skill`, `assafelovic/gpt-researcher`, or `LearningCircuit/local-deep-research`.

### Trap 4: Post-Fakespot Academic Fake-Review Repos & Metered SaaS Teasers
- **Repos:**
  - [`SayamAlt/Fake-Reviews-Detection`](https://github.com/SayamAlt/Fake-Reviews-Detection) (**109 stars**, `pushed_at`: `2022-04-14`, No license) & [`TrueStarHQ/browser-extension`](https://github.com/TrueStarHQ/browser-extension) (**22 stars**, **Archived: `True`**, `pushed_at`: `2025-09-03`, MIT).
  - [`oxylabs/amazon-scraper`](https://github.com/oxylabs/amazon-scraper) (**3,420 stars**, `pushed_at`: `2026-12-02`, No license) & [`apiguru-app/amazon-scraper-v2`](https://github.com/apiguru-app/amazon-scraper-v2) (**241 stars**, `pushed_at`: `2026-11-28`, Apache-2.0).
- **Why they're traps:** After Mozilla retired Fakespot in July 2025, GitHub fake-review search results remain dominated by outdated student Jupyter notebooks (TF-IDF / Logistic Regression trained on pre-LLM Yelp/Kaggle datasets that completely fail on 2026 GPT/Claude-written incentivized reviews) or archived browser extensions. Meanwhile, high-star "Amazon Scraper" repos from Oxylabs and APIGuru are **marketing READMEs / thin clients for metered paid APIs** (3 free calls/day or 100-request trials), not self-hosted scrapers.
- **Verdict:** **Skip (Dead/Fragile)** — use `omkarcloud/amazon-scraper` or `D4Vinci/Scrapling` for real open-source extraction, and solve fake-review filtering via cross-platform triangulation (below).

---

## Build vs. Borrow Takeaways & Real Gaps Worth Building Yourself

### 1. What to BORROW Immediately (Zero Custom Code Needed)
Assemble a composable **Antigravity Consumer Product Research Stack** in ~20 minutes using existing MIT/BSD/Apache tools:
- **Recent buzz, recalls & cross-platform sentiment (last 30 days):** Install [`mvanhorn/last30days-skill`](https://github.com/mvanhorn/last30days-skill) (`SKILL.md` + MCP).
- **Multi-year Reddit / `r/BuyItForLife` deep dives:** Connect [`jordanburke/reddit-mcp-server`](https://github.com/jordanburke/reddit-mcp-server) in keyless Arctic Shift mode.
- **YouTube lab tests & teardowns:** Connect [`jkawamoto/mcp-youtube-transcript`](https://github.com/jkawamoto/mcp-youtube-transcript) via `uvx`.
- **Specialist forums & lab review sites (RTINGS, Home-Barista, Head-Fi, Wirecutter):** Connect [`D4Vinci/Scrapling`](https://github.com/D4Vinci/Scrapling) MCP (`uvx scrapling`) for anti-bot sites and [`unclecode/crawl4ai`](https://github.com/unclecode/crawl4ai) for clean Markdown extraction.
- **Post-research price-drop & restock alerts:** Self-host [`jez500/pricebuddy`](https://github.com/jez500/pricebuddy) (for multi-store price history) or [`dgtlmoon/changedetection.io`](https://github.com/dgtlmoon/changedetection.io) (for plain-English LLM price/restock rules).

### 2. What to WRAP as Thin Antigravity Skills / MCPs (<100 Lines of Glue)
- **`omkarcloud/amazon-scraper` MCP wrapper:** Run `omkarcloud/amazon-scraper` locally via Docker and expose 4 targeted MCP tools (`get_amazon_product`, `get_amazon_offers`, `get_amazon_top_reviews`, `search_amazon`) so Antigravity can pull live ASIN pricing, Buy Box FBA status, rating histograms, and `"customers_say"` without hitting CAPTCHAs manually.
- **Local `ArthurHeitmann/arctic_shift` Subreddit DuckDB Index:** Download `.zst` dumps for ~15 evergreen buyer subreddits (`r/BuyItForLife`, `r/Appliances`, `r/Coffee`, `r/Headphones`, `r/Mattress`, `r/VacuumCleaners`, `r/SkincareAddiction`, `r/Ultralight`, `r/GoodyearWelt`, etc.) into a local DuckDB/FTS5 database and expose a single `search_bifl_archive(query, min_score, min_age_years)` tool. This solves both **longitudinal durability** and **insulates you completely from Reddit's March 2027 API shutdown**.

### 3. Five Real Gaps Worth Building Yourself (Nobody Has Solved These Open-Source Yet)

1. **Cross-Platform "Astroturf & Fake-Review Triangulator" (The Real Post-Fakespot Replacement):**
   - *Why nothing on GitHub solves it:* Amazon's login wall killed open-source bulk review scraping, and single-platform TF-IDF classifiers cannot detect modern LLM-generated Amazon Vine / incentivized reviews.
   - *What to build:* An Antigravity skill/workflow that **never trusts Amazon stars alone** — it computes a **Trust Divergence Score** by comparing: (a) Amazon's rating histogram shape (e.g., suspicious J-curve + sudden `"bought_past_month"` spike + generic alphabet-soup brand + `"customers_say"` fluff from `omkarcloud/amazon-scraper`) against (b) unprompted mentions & failure complaints in Arctic Shift / Reddit comments, (c) YouTube independent teardown transcripts (`jkawamoto/mcp-youtube-transcript`) noting sponsor disclosures (`"this video is sponsored by..."`), and (d) whether the product is an OEM white-label clone via reverse image/title matching.

2. **"Silent Enshittification / Stealth Revision" Detector (Time-Stratified Sentiment):**
   - *Why nothing on GitHub solves it:* `last30days-skill` only sees the last 30 days; static review sites (Wirecutter/RTINGS) test a product once at launch and rarely re-test 18 months later when a manufacturer swaps metal gears for plastic or gets bought by private equity.
   - *What to build:* A time-bucketed analyzer over Arctic Shift + `last30days-skill` that splits owner comments into **Cohort A (launch / >2 years ago)** vs. **Cohort B (recent 6–12 months)** and explicitly flags **quality-regression deltas** (*"loved the 2022–2024 units, but 2026 batches fail at the motor/hinge after 4 months"*).

3. **True "Total Cost of Ownership" (TCO) & Repairability Matrix Generator:**
   - *Why nothing on GitHub solves it:* Price trackers (`PriceBuddy`, `changedetection.io`) only track sticker price, completely ignoring proprietary filter/cartridge/subscription lock-in (printers, air purifiers, robot vacuums, coffee pods, smart home hubs), spare-part availability, and warranty exclusion clauses.
   - *What to build:* A structured Antigravity research rubric & output schema (e.g., an interactive comparison widget like `/xi-flight-table` adapted for products) that forces extraction of **Sticker Price + 3-Year Consumables/Subscription Cost + Replacement Part Availability (iFixit/manufacturer) + Known Common Failure Mode + Verified Street-Low Price**.

4. **Sponsor-Disclosure & Affiliate-Bias Stripper for YouTube & Web Reviews:**
   - *Why nothing on GitHub solves it:* General deep-research agents (`gpt-researcher`, `local-deep-research`) weight SEO affiliate sites and sponsored YouTube videos equally alongside independent buyers.
   - *What to build:* A lightweight pre-synthesis filter in your product-research skill that scans fetched YouTube transcripts and web articles for disclosure markers (SponsorBlock segments/API, `"sent this over for review"`, affiliate link density, review-sample disclaimers) and automatically **down-weights or tags sponsored/free-unit reviewers** separately from self-purchased long-term owners.

5. **Unified "Product Deep Research" Antigravity Skill (`SKILL.md`) Orchestrating the Full Funnel:**
   - *What to build:* Instead of deploying a heavy monolith like DeerFlow or GPT-Researcher, build a crisp **~150-line Antigravity `SKILL.md` + thin Python helper** that orchestrates the 5-stage consumer buying funnel using your borrowed MCPs in parallel:
     1. **Clarify constraints** (budget, must-have specs, lifespan goal, dealbreakers)
     2. **Candidate discovery** (`last30days-skill` + local Arctic Shift BIFL archive + web lab reviews via `crawl4ai`)
     3. **Deep due diligence in parallel** (YouTube teardowns via `mcp-youtube-transcript` + specialty forums via `Scrapling` + time-stratified failure/enshittification check + sponsor-bias tagging)
     4. **Live market & trust check** (`omkarcloud/amazon-scraper` for Buy Box, rating histogram, `"customers_say"` + Trust Divergence check + TCO/consumables math)
     5. **Decision output + optional price watch** (interactive comparison matrix + 1-click registration into `PriceBuddy` or `changedetection.io` for the top 2 finalists).
