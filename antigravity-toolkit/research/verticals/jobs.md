# Job Hunting Open-Source GitHub Research Report

> **Verified Snapshot Date:** `2026-12-07`  
> **Verification Method:** Every live GitHub URL, star count, default-branch commit date, push timestamp, archived status, license, and code/README architecture below was verified live via authenticated `gh api` on `2026-12-07`.

---

## Executive Summary

The open-source job-hunting ecosystem underwent a major architectural shift in 2025–2026:

1. **Direct Public ATS APIs Beat Board Scraping:** Scraping LinkedIn, Indeed, and Glassdoor HTML has become increasingly brittle due to Cloudflare, TLS fingerprinting, HTTP 429 walls, and LinkedIn account bans. Meanwhile, major tech & startup Applicant Tracking Systems (**Greenhouse, Lever, Ashby, Workday, SmartRecruiters, Workable, Rippling**) expose clean, unauthenticated public JSON/XML endpoints. Open-source libraries like **`kalil0321/ats-scrapers`** (100+ ATS & Big Tech scrapers) and **`amikai/openings-mcp`** (41,000+ career sites in a single Go MCP binary) give faster, cleaner, zero-ban-risk job discovery than LinkedIn.
2. **Local AI Coding-Agent Skills & MCPs Replaced Fragile Web Monoliths:** Two MIT-licensed local agent frameworks—**`career-ops-hq/career-ops`** (87.2K stars, shipping native `.antigravitycli/skills/career-ops/SKILL.md`) and **`ai-job-search-dev/ai-job-search`** (75.0K stars)—now dominate the workflow layer (portal scanning, CV-to-JD fit scoring, tailored resume drafting, interview prep) with strict **human-in-the-loop submission** ("you press Submit").
3. **First-Party MCP Coverage Finally Arrived:** **`speedyapply/JobSpy`** now ships an official first-party MCP server (`uvx mcp-jobspy@latest`), **`Levels-fyi/levels-fyi-plugin`** provides an official **Antigravity plugin + remote MCP** for verified compensation & leveling data, and **`Gsync/jobsync`** bundles a self-hosted tracker with an MCP server.
4. **Company/Interview Reviews Remain the Biggest Open-Source Weak Spot:** While **Levels.fyi** now has an official free MCP, **Glassdoor** scraping requires TLS impersonation (`curl_cffi`) or hosted scraping credits (`HasData/glassdoor-mcp`), and **TeamBlind** has **zero reliable live open-source scrapers** due to corporate-email verification and anti-bot gating.

### Master Comparison Matrix (Verified 2026-12-07)

| Repo | Stars | Last Commit | License | Sub-Vertical | Anti-Bot / Ban Risk | Antigravity Readiness | Verdict |
|---|---:|---|---|---|---|---|---|
| [career-ops-hq/career-ops](https://github.com/career-ops-hq/career-ops) | 87,168 | 2026-12-07 | MIT | End-to-End Local Job Agent | Low (public ATS APIs + human submit) | **Native `.antigravitycli` Skill** | **Use As-Is** |
| [ai-job-search-dev/ai-job-search](https://github.com/ai-job-search-dev/ai-job-search) | 74,953 | 2026-12-07 | MIT | Local AI Job Pipeline & Drafter | Low (community CLIs + `robots_check`) | Claude Code + Python/Bun/LaTeX | **Mine for Architecture** |
| [srbhr/Resume-Matcher](https://github.com/srbhr/Resume-Matcher) | 29,526 | 2026-11-16 *(pushed 12-06)* | Apache-2.0 | Resume-to-JD Matcher & Builder | None (local input) | Heavy Next.js + Python/Docker app | **Mine for Architecture** |
| [speedyapply/JobSpy](https://github.com/speedyapply/JobSpy) | 4,974 | 2026-11-20 | MIT | Multi-Board Job Scraper + MCP | Med IP 429s / **Zero acct ban** (guest API) | **Ready MCP (`uvx mcp-jobspy@latest`)** | **Use As-Is** |
| [stickerdaniel/linkedin-mcp-server](https://github.com/stickerdaniel/linkedin-mcp-server) | 4,418 | 2026-12-07 | Apache-2.0 | LinkedIn Browser-Session MCP | **High personal acct ban risk** | **Ready MCP (`uvx`)** | **Fork/Wrap as Skill/MCP** *(read-only, cautious)* |
| [Gsync/jobsync](https://github.com/Gsync/jobsync) | 1,577 | 2026-12-01 *(pushed 12-07)* | MIT | Self-Hosted Tracker + ATS Scanner | Low (public GH/Lever/Ashby APIs) | Docker app + **Built-in MCP** | **Use As-Is** |
| [yc-oss/api](https://github.com/yc-oss/api) | 275 | 2026-12-07 | None *(public data)* | YC Startup Directory JSON API | None (static GitHub Pages JSON) | Direct HTTP JSON fetch | **Use As-Is** |
| [kalil0321/ats-scrapers](https://github.com/kalil0321/ats-scrapers) | 224 | 2026-12-04 | MIT | 100+ ATS & Career-Page Scrapers | Low (public ATS APIs; proxies for WF) | Clean Python lib + Parquet dataset | **Fork/Wrap as Skill/MCP** |
| [Riley-Dorrington/job-board-aggregator](https://github.com/Riley-Dorrington/job-board-aggregator) | 190 | 2026-12-06 | MIT | 20K-Company Multi-ATS Daily ETL | Low (public ATS APIs + XML feed) | Python ETL + GitHub Actions | **Mine for Architecture** |
| [amikai/openings-mcp](https://github.com/amikai/openings-mcp) | 111 | 2026-10-26 | MIT | 41K+ Career Sites & Board MCP | Low–Med (public ATS + public LI/Indeed) | **Ready Go MCP Binary (`brew`/Docker)** | **Use As-Is** |
| [rishilahoti/ashby-job-scraper](https://github.com/rishilahoti/ashby-job-scraper) | 76 | 2026-12-06 | MIT + Commons Clause v1.0 | 15-Source ATS/YC/Wellfound Aggregator | Low–Med (ATS APIs + Common Crawl CDX) | Node + PostgreSQL + Next.js stack | **Mine for Architecture** |
| [Levels-fyi/levels-fyi-plugin](https://github.com/Levels-fyi/levels-fyi-plugin) | 1 *(official org)* | 2026-12-05 | MIT | Official Comp, Leveling & Job MCP | **None (official first-party MCP)** | **Native Antigravity Plugin + MCP** | **Use As-Is** |
| *Watchlist:* [HasData/glassdoor-mcp](https://github.com/HasData/glassdoor-mcp) | 7 | 2026-12-07 | MIT | Hosted Glassdoor Jobs & Reviews MCP | None locally (managed proxy backend) | **Ready Remote MCP** (100 free calls/mo) | **Use As-Is** |
| *Watchlist:* [omkarcloud/glassdoor-scraper](https://github.com/omkarcloud/glassdoor-scraper) | 3 | 2026-11-17 | MIT | Self-Hosted Glassdoor GraphQL Scraper | High Cloudflare friction on datacenter IPs | Python HTTP API (`curl_cffi` + Bottle) | **Mine for Architecture** |

---

## LinkedIn, Anti-Bot & Account-Ban Risk Briefing

Before choosing any repo, separate **IP rate-limiting** (annoying, fixable with throttling/proxies) from **personal account-ban risk** (career-damaging):

| Risk Tier | Mechanism | Examples | Real-World Failure Mode |
|---|---|---|---|
| **Tier 0 — Zero Account Risk** | Official public ATS JSON APIs (`boards-api.greenhouse.io`, `api.lever.co`, `api.ashbyhq.com`, Workday CXS POST), Algolia company indices, first-party MCPs | `kalil0321/ats-scrapers`, `career-ops`, `amikai/openings-mcp` (ATS mode), `yc-oss/api`, `Levels-fyi/levels-fyi-plugin` | Occasional endpoint schema drift or missing company slug; **zero personal account exposure**. |
| **Tier 1 — IP Throttling Only (No Login)** | Unauthenticated public/guest endpoints (e.g., LinkedIn `/jobs-guest/jobs/api/seeMoreJobPostings/search`, Indeed public mobile/GraphQL search) | `speedyapply/JobSpy` (`mcp-jobspy`), `amikai/openings-mcp` (LinkedIn/Indeed public mode) | HTTP 429 rate limits after ~10–50 rapid pages from one IP; Glassdoor Cloudflare challenges. **Personal LinkedIn account is never touched.** |
| **Tier 2 — High Personal Account Ban Risk** | Authenticated browser sessions (Playwright/Patchright Chromium) or stolen/exported `li_at` session cookies driving your logged-in LinkedIn account | `stickerdaniel/linkedin-mcp-server`, `spinlud/py-linkedin-jobs-scraper` (★498, MIT, `2026-12-07`), `joeyism/linkedin_scraper` | Directly violates LinkedIn User Agreement §8.2. Triggers identity-verification checkpoints, shadow throttling, temporary locks, or permanent bans—especially when scraping profiles at scale or triggering messaging/connection actions. Unofficial Voyager API clients (e.g., the once-popular `tomquirk/linkedin-api`, now **HTTP 404 / removed**) routinely disappear under legal/enforcement pressure. |
| **Tier 3 — Critical Account + Career Risk** | Unattended mass auto-application bots submitting forms / Easy Apply in bulk | `feder-cr/Jobs_Applier_AI_Agent` (AIHawk), `Pickle-Pixel/ApplyPilot` | Permanent LinkedIn suspension, ATS spam blacklisting, and hallucinated screening answers submitted under your legal identity. |

**Rule of Thumb:** Use **Tier 0** (direct ATS APIs) as your primary daily discovery backbone, **Tier 1** (`JobSpy` / `openings-mcp` guest endpoints) for broad ad-hoc sweeps, and avoid **Tier 2/3** entirely on your primary LinkedIn account (or restrict Tier 2 strictly to occasional read-only lookups via a stripped-down MCP with zero write tools).

---

## Top 12 Verified Open-Source Repositories

### A. End-to-End Local AI Job Agents, Resume-to-JD Matchers & Trackers

#### 1. `career-ops-hq/career-ops` *(formerly `santifer/career-ops`)*
- **GitHub URL:** https://github.com/career-ops-hq/career-ops
- **Stars / Last Commit / License:** **87,168** | `2026-12-07` (`archived: false`) | **MIT**
- **What it does & boards/ATS covered:** The breakout 2026 local-first AI job search command center. Scans target portals, verifies whether postings are still live, scores each JD 1–5 against your master `cv.md`, tailors ATS-friendly HTML/PDF/LaTeX resumes and cover letters, maintains a STAR interview story bank, and tracks applications in git-diffable markdown (`data/applications.md`, `data/pipeline.md`) with a derived SQLite index and optional web/Go dashboard. Its default zero-token scanner (`scan.mjs`) targets **Greenhouse, Ashby, and Lever public JSON APIs** plus per-company local parsers, falling back to agent-driven Playwright/WebSearch only when needed.
- **Scraping mechanism & anti-bot/account-ban fragility:** **Low risk.** Level 0 (`scan.mjs`) hits public ATS JSON APIs with zero authentication and zero LLM tokens. Strictly enforces **human-in-the-loop submission**—it drafts and prepares forms, but never auto-clicks Submit.
- **Antigravity readiness:** **First-class native support.** Explicitly lists Antigravity in `ARCHITECTURE.md` and ships `.antigravitycli/skills/career-ops/SKILL.md` alongside Claude Code, Codex, Cursor, and Gemini CLI integrations.
- **Verdict:** **Use As-Is** *(Install as an Antigravity skill right away; customize `config/profile.yml`, `cv.md`, and your company portal list rather than reinventing the pipeline.)*

#### 2. `ai-job-search-dev/ai-job-search`
- **GitHub URL:** https://github.com/ai-job-search-dev/ai-job-search
- **Stars / Last Commit / License:** **74,953** | `2026-12-07` (`archived: false`) | **MIT**
- **What it does & boards/ATS covered:** Local-first AI job application framework organized around six structured commands (`/setup`, `/scrape`, `/rank`, `/apply`, `/interview`, `/outcome`). Notable for its **drafter-reviewer multi-agent loop** for LaTeX CVs and forward-looking cover letters, `company_research/` workflows, `salary_lookup.py`, and modular regional/board portal CLIs maintained separately in `ai-job-search-dev/community-portals`.
- **Scraping mechanism & anti-bot/account-ban fragility:** **Low risk.** Ships explicit safety rails in `tools/` (`robots_check.py`, `posting_guard.py`, `security_guards.py`, `scrape_state.py`) and delegates board fetching to user-selected community portal CLIs (Bun/Python). Human-in-the-loop only.
- **Antigravity readiness:** **Moderate.** Built specifically around Claude Code slash commands + Bun + Python + TinyTeX/LaTeX (`lualatex`/`xelatex`), so running it unmodified in Antigravity requires adapting its `.claude/` prompts and installing a LaTeX toolchain.
- **Verdict:** **Mine for Architecture** *(If you adopt `career-ops` for Antigravity, cherry-pick `ai-job-search`'s drafter-reviewer prompt pattern, `posting_guard.py`, `robots_check.py`, and `verify_pdf.py`/`verify_layout.py` checks.)*

#### 3. `srbhr/Resume-Matcher`
- **GitHub URL:** https://github.com/srbhr/Resume-Matcher
- **Stars / Last Commit / License:** **29,526** | `2026-11-16` *(pushed `2026-12-06`, `archived: false`)* | **Apache-2.0**
- **What it does & boards/ATS covered:** Self-hosted AI resume-to-JD matcher, ATS keyword/skills gap analyzer, resume tailor, cover-letter writer, and PDF/DOCX renderer supporting 100+ local and remote LLMs (Ollama, Claude, OpenAI, Gemini, DeepSeek). Purely post-discovery (you paste or queue target JDs; it does not scrape job boards).
- **Scraping mechanism & anti-bot/account-ban fragility:** **None.** Operates entirely on local resumes and pasted JDs.
- **Antigravity readiness:** **Low (Web Monolith).** Full-stack Next.js + Python backend + Docker Compose (`docker-compose.yml` / Postgres). Great visual web UI for human editing, but heavy if you want lightweight Antigravity CLI/skill automation.
- **Verdict:** **Mine for Architecture** *(Borrow its ATS keyword/embedding scoring rubric and template rendering if needed; skip running the full web stack if you already use `career-ops` or Antigravity skills.)*

#### 4. `Gsync/jobsync`
- **GitHub URL:** https://github.com/Gsync/jobsync
- **Stars / Last Commit / License:** **1,577** | `2026-12-01` *(pushed `2026-12-07`, `archived: false`)* | **MIT**
- **What it does & boards/ATS covered:** Privacy-first self-hosted job application tracker (TypeScript/Next.js + SQLite/Postgres + Docker + published Chrome extension) with local/cloud LLM resume review, interview Question Bank, activity timelines, **scheduled automated job discovery** across built-in directories of **2,400+ Greenhouse, 1,160+ Lever (US + EU), and 1,860+ Ashby** companies, and a **built-in MCP server**.
- **Scraping mechanism & anti-bot/account-ban fragility:** **Low risk.** Automated discovery queries public unauthenticated Greenhouse, Lever, and Ashby JSON APIs; performs fast local heuristic ranking first and only invokes LLMs on top candidates to cap token costs.
- **Antigravity readiness:** **High (via MCP).** Even though the core tracker runs in Docker, its built-in MCP server lets Antigravity directly log discovered jobs, deduplicate companies/roles, auto-score JD fit against your default resume, and append interview questions to your Question Bank straight from chat.
- **Verdict:** **Use As-Is** *(The strongest self-hosted Kanban CRM + MCP backend if you want a visual database/dashboard paired with Antigravity agents.)*

---

### B. Multi-Board, Direct ATS & Startup Career-Page Scrapers / MCPs

#### 5. `speedyapply/JobSpy`
- **GitHub URL:** https://github.com/speedyapply/JobSpy
- **Stars / Last Commit / License:** **4,974** | `2026-11-20` (`archived: false`) | **MIT**
- **What it does & boards/ATS covered:** The de facto standard MIT Python library (`python-jobspy`) for concurrent multi-board scraping into Pandas DataFrames, JSON, or CSV—covering **LinkedIn (public guest search), Indeed, ZipRecruiter, Glassdoor, SEEK (JobStreet & Jobsdb), Naukri, HelloWork, Bayt, and BDJobs**. **Crucial 2026 update:** The repo now ships an **official first-party MCP server** in `mcp/` published to PyPI as `mcp-jobspy` (`uvx mcp-jobspy@latest`), largely superseding older third-party wrappers like [borgius/jobspy-mcp-server](https://github.com/borgius/jobspy-mcp-server) (★133, last commit `2026-03-13`, no license).
- **Scraping mechanism & anti-bot/account-ban fragility:** **Tier 1 (IP blocks only, zero personal account risk).** Uses LinkedIn's unauthenticated public Guest API (`/jobs-guest/jobs/api/seeMoreJobPostings/search`), Indeed's mobile API, and HTTP clients with optional proxy rotation (`proxies=[...]`). **Known breakages/limits (documented in repo README):** *Google Jobs is currently unavailable*, and LinkedIn/Glassdoor aggressively return HTTP 429 after sustained pagination without residential proxies or cooldown delays.
- **Antigravity readiness:** **Ready out of the box.** One-line MCP config (`command: "uvx"`, `args: ["mcp-jobspy@latest"]`) plus CLI (`jobspy ... -o jobs.jsonl`) and clean Python API (`scrape_jobs()`).
- **Verdict:** **Use As-Is** *(Use via `mcp-jobspy` for ad-hoc broad market sweeps across LinkedIn/Indeed/Glassdoor, keeping volumes modest or behind proxies; rely on direct ATS tools below for high-frequency company monitoring.)*

#### 6. `kalil0321/ats-scrapers` *(by Stapply)*
- **GitHub URL:** https://github.com/kalil0321/ats-scrapers
- **Stars / Last Commit / License:** **224** | `2026-12-04` (`archived: false`) | **MIT**
- **What it does & boards/ATS covered:** The highest-leverage scraping library in this entire vertical. One actively maintained MIT Python package containing **100+ dedicated scrapers** across ATS platforms (`greenhouse`, `lever`, `ashby`, `workday`, `smartrecruiters`, `workable`, `rippling`, `icims`, `bamboohr`, `oracle`, `successfactors`, `eightfold`, `personio`, `teamtailor`, `recruitee`, `pinpoint`, `dayforce`, `ukg`, `taleo`, `avature`, `paylocity`, `gem`), **direct Big Tech career APIs** (`google`, `meta`, `amazon`, `apple`, `uber`, `tesla`, `bytedance`, `tiktok`), **startup/remote boards** (`ycombinator`, `wellfound`, `remoteok`, `weworkremotely`, `usajobs`, `welcometothejungle`), and a **free public Parquet/JSON dataset** (`storage.stapply.ai/jobs/v1/manifest.json`) normalized to one schema.
- **Scraping mechanism & anti-bot/account-ban fragility:** **Low risk on ATS/direct APIs; moderate on Wellfound/protected sites.** Uses clean typed HTTP fetchers against official public ATS JSON APIs with built-in throttling and optional stealth/cloud browser fallbacks (`_cloakbrowser.py`, `cloud_browser.py`) only for heavily protected boards. Zero personal account credentials required.
- **Antigravity readiness:** **High (Python library, needs thin Skill/MCP wrapper).** Clean `pyproject.toml`/`uv.lock` package with typed Pydantic-style models and a single normalized `JOB_SCHEMA.md`—takes <100 lines of Python to expose as an Antigravity MCP or cron skill.
- **Verdict:** **Fork/Wrap as Skill/MCP** *(Do NOT write your own Greenhouse/Lever/Ashby/Workday/FAANG scrapers—wrap `ats-scrapers` or query its free open Parquet dataset directly.)*

#### 7. `amikai/openings-mcp`
- **GitHub URL:** https://github.com/amikai/openings-mcp
- **Stars / Last Commit / License:** **111** | `2026-10-26` (`archived: false`) | **MIT**
- **What it does & boards/ATS covered:** Single standalone Go binary MCP server covering **41,000+ company career sites** across 19 ATS platforms (**Workday, Ashby, Greenhouse, Lever, SmartRecruiters, Workable, Rippling, iCIMS, Oracle Recruiting Cloud, SAP SuccessFactors, Eightfold, Teamtailor, Recruitee, JOIN, UKG Pro, Dayforce, Avature, BambooHR, ADP**), plus **dedicated Big Tech career sites** (**Google, Meta, Amazon, Apple, TSMC**), **public LinkedIn & Indeed search**, and regional boards (104, Cake, Jobindex, Mynavi, freehire.me). Also accepts arbitrary careers-page URLs outside the built-in roster.
- **Scraping mechanism & anti-bot/account-ban fragility:** **Low risk (ATS/Big Tech); Tier 1 IP throttling (LinkedIn/Indeed public).** Calls public unauthenticated web endpoints directly from Go with zero headless browser overhead and zero user credentials. README advises reasonable personal-use query rates and warns that fetching full JDs across many roles burns LLM context tokens quickly.
- **Antigravity readiness:** **Ready out of the box.** Installs cleanly via `brew install --cask amikai/tap/openings-mcp`, `go install`, GitHub Releases binary, or multi-arch Docker (`ghcr.io/amikai/openings-mcp`), speaking standard local HTTP/stdio MCP.
- **Verdict:** **Use As-Is** *(Fastest zero-Python, zero-browser way to give Antigravity live search across 41K+ company ATS boards and FAANG career sites.)*

#### 8. `Riley-Dorrington/job-board-aggregator`
- **GitHub URL:** https://github.com/Riley-Dorrington/job-board-aggregator
- **Stars / Last Commit / License:** **190** | `2026-12-06` (`archived: false`) | **MIT**
- **What it does & boards/ATS covered:** Multithreaded Python ETL indexing **1,000,000+ active openings from 20,000+ companies** across **9 ATS platforms** (Greenhouse, Lever, Ashby, Workday, BambooHR, iCIMS, Paylocity, Join APIs + Workable's public XML customer feed), updated daily via GitHub Actions into chunked gzipped JSON served by a static client-side search UI (`riley-dorrington.github.io/job-board-aggregator`).
- **Scraping mechanism & anti-bot/account-ban fragility:** **Low risk.** Pure `concurrent.futures` HTTP polling against public ATS endpoints and Workable's bulk XML feed; zero authentication, zero browser automation.
- **Antigravity readiness:** **Low (Batch ETL + Static Site).** Not an MCP/CLI tool, but its MIT-licensed `data/` company-slug registry and GitHub Actions daily-snapshot architecture are immediately reusable.
- **Verdict:** **Mine for Architecture** *(Mine its 20,000-company ATS slug list and zero-server GitHub Actions daily-ETL pattern if building a personal watch-list pipeline.)*

#### 9. `rishilahoti/ashby-job-scraper`
- **GitHub URL:** https://github.com/rishilahoti/ashby-job-scraper
- **Stars / Last Commit / License:** **76** | `2026-12-06` (`archived: false`) | **MIT + Commons Clause v1.0** *(source-available; free for personal use, commercial resale prohibited)*
- **What it does & boards/ATS covered:** Full-stack Node.js + PostgreSQL + Next.js aggregator pulling **850K+ jobs from 23,000+ companies across 15 sources** (Ashby, Greenhouse, Lever, Workday, SmartRecruiters, Workable, Recruitee, Teamtailor, Pinpoint, Keka, Rippling, Personio, Breezy, **Y Combinator**, and **Wellfound**) with job-change tracking (`first_seen` / removed). Its standout engineering feature is a **self-growing company registry powered by the Common Crawl CDX API** that automatically discovers and verifies new ATS boards daily without manual JSON curation.
- **Scraping mechanism & anti-bot/account-ban fragility:** **Low risk on ATS; moderate on Wellfound.** Per-source fetch/normalize adapters hit public APIs; Common Crawl CDX solves the hardest maintenance problem in ATS scraping (discovering which companies migrated to Ashby/Greenhouse/Lever).
- **Antigravity readiness:** **Low (Full-Stack App).** Requires Docker/PostgreSQL/Next.js; better mined than deployed just for personal Antigravity usage.
- **Verdict:** **Mine for Architecture** *(Steal its Common Crawl CDX ATS-board discovery pipeline, change-detection schema, and YC/Wellfound adapters—respecting the Commons Clause non-commercial restriction.)*

#### 10. `yc-oss/api`
- **GitHub URL:** https://github.com/yc-oss/api
- **Stars / Last Commit / License:** **275** | `2026-12-07` (`archived: false`) | **None** *(public community JSON dataset repo)*
- **What it does & boards/ATS covered:** Daily GitHub Actions–refreshed public JSON API of **6,413 launched Y Combinator companies** (51 batches, 59 industries, 338 tags) pulled cleanly from YC's Algolia search index and published to GitHub Pages (`https://yc-oss.github.io/api/companies/all.json`, `hiring.json`, plus daily diffs at `changes/latest.json`).
- **Scraping mechanism & anti-bot/account-ban fragility:** **Zero fragility / Zero ban risk.** Queries YC's public Algolia index rather than scraping `workatastartup.com` behind Selenium logins (older scrapers like `Nneji123/ycombinator-scraper` and `jwc20/waasuapi` haven't been updated since 2024).
- **Antigravity readiness:** **Trivial.** Direct HTTP `GET` to static JSON endpoints; pairs cleanly with `kalil0321/ats-scrapers` or `amikai/openings-mcp` to resolve YC hiring companies to live Ashby/Greenhouse/Lever openings.
- **Verdict:** **Use As-Is** *(Best seed feed for tracking newly funded / actively hiring YC startups without touching brittle Workatastartup Selenium scripts.)*

---

### C. LinkedIn-Specific MCP & Company / Compensation / Interview Review Aggregators

#### 11. `stickerdaniel/linkedin-mcp-server`
- **GitHub URL:** https://github.com/stickerdaniel/linkedin-mcp-server
- **Stars / Last Commit / License:** **4,418** | `2026-12-07` (`archived: false`) | **Apache-2.0**
- **What it does & boards/ATS covered:** The most popular and actively maintained open-source LinkedIn MCP server (`uvx mcp-server-linkedin@latest` or Docker; supports stdio, streamable-HTTP with bearer auth, and MCP Apps inline login). Exposes tools for reading LinkedIn person profiles, company pages/employees, job searches, and LinkedIn inbox messaging/connection requests.
- **Scraping mechanism & anti-bot/account-ban fragility:** **Tier 2 — High personal account-ban risk.** Launches a **Patchright Chromium browser** (`~/.linkedin-mcp`) reusing your signed-in local LinkedIn session/cookies. Although Patchright mitigates basic Playwright fingerprint detection, LinkedIn actively enforces §8.2 against automated authenticated access—high-volume scraping or automated messaging/connection requests can lock or permanently restrict your LinkedIn account. Note also frequent minor DOM breakage (active daily fix PRs like `#1609` and `#1597`).
- **Antigravity readiness:** **Ready MCP**, with `.gemini/`, `.claude-plugin/`, `.cursor-plugin/`, and `.mcp.json` configs.
- **Verdict:** **Fork/Wrap as Skill/MCP** *(Do **NOT** use this for bulk job scraping or automated outreach on your main account—use `JobSpy`/`openings-mcp` for jobs instead. If you need occasional hiring-manager/company research inside Antigravity, fork or configure it strictly read-only with messaging/connect tools disabled and tight per-session call caps.)*

#### 12. `Levels-fyi/levels-fyi-plugin`
- **GitHub URL:** https://github.com/Levels-fyi/levels-fyi-plugin
- **Stars / Last Commit / License:** **1** *(newly launched Dec 2026 by the official `Levels-fyi` GitHub org, created Nov 2019 with verified website `www.levels.fyi`)* | `2026-12-05` (`archived: false`) | **MIT**
- **What it does & boards/ATS covered:** **Official Levels.fyi plugin and remote MCP server (`https://mcp.levels.fyi/`)** providing live compensation benchmarks (base/equity/bonus by job family, company, level, and location), cross-company level mappings, job-offer evaluation/comparison, and open job search. Free for individuals; no account required for read queries.
- **Scraping mechanism & anti-bot/account-ban fragility:** **Zero fragility / Zero ban risk.** First-party official MCP endpoint—renders brittle Selenium Levels.fyi crawlers (e.g., `alecwu44743/levelsfyi-crawler`, stale since May 2024) completely obsolete.
- **Antigravity readiness:** **Native Antigravity Partner Plugin.** Its README explicitly documents one-command Antigravity installation: `agy plugin install https://github.com/Levels-fyi/levels-fyi-plugin` (or via Antigravity Marketplace `antigravity-plugins-partners/plugins/levels-fyi`).
- **Verdict:** **Use As-Is** *(Instant win—eliminates the entire compensation/leveling scraping problem natively inside Antigravity.)*

#### Bonus Watchlist: Glassdoor, TeamBlind & Reddit Company/Interview Reviews
Because employee reviews and interview questions sit behind much tougher anti-bot walls than public ATS boards, the open-source landscape here is sparse and fragile:
- **[HasData/glassdoor-mcp](https://github.com/HasData/glassdoor-mcp)** (★7 | `2026-12-07` | **MIT**) — Hosted read-only Glassdoor MCP (`https://mcp.hasdata.com/mcp?apis=glassdoor`) exposing 3 tools: job listings, full job details with employer rating + salary provenance, and company employee reviews (pros/cons + 6 sub-ratings) across US + 22 regional sites. Gives **1,000 free credits/month (100 calls, no card)**. **Verdict: Use As-Is** for low-volume company due diligence without maintaining Cloudflare bypass infrastructure.
- **[omkarcloud/glassdoor-scraper](https://github.com/omkarcloud/glassdoor-scraper)** (★3 | `2026-11-17` | **MIT**) — Self-hosted Python HTTP server (`bottle` + `curl_cffi` TLS impersonation + optional Patchright cookie-minting daemon) implementing **25 reverse-engineered Glassdoor GraphQL endpoints** (`companies`, `reviews`, `salaries`, `interviews`, `jobs`, `community`). High Cloudflare fragility from datacenter IPs without residential proxies/cookie minting, and very early community adoption (★3). **Verdict: Mine for Architecture** *(valuable reference for Glassdoor's GraphQL query schemas and interview-review parsers; too brittle to depend on without proxy ops).*
- **TeamBlind (`teamblind.com`) Reality Check:** Blind requires verified corporate email authentication and enforces aggressive Cloudflare + login gating. There is **no maintained, reliable open-source live Blind scraper** on GitHub—popular search hits like [HarshCasper/Blind-App-Reviews](https://github.com/HarshCasper/Blind-App-Reviews) (★16 | `2022-05-09` | MIT) are frozen 2022 CSV snapshots. For Blind and Reddit (`r/cscareerquestions`, `r/ExperiencedDevs`, company subreddits) sentiment, use **web search / Reddit search skills** rather than custom auth-gated scrapers.

---

## Famous Dead, Stale & Ban-Risk Traps to Avoid

Do **not** waste time installing or building on top of these high-star traps:

#### 1. `feder-cr/Jobs_Applier_AI_Agent` *(AIHawk / formerly `Auto_Jobs_Applier_AIHawk`)*
- **GitHub URL:** https://github.com/feder-cr/Jobs_Applier_AI_Agent
- **Stars / Last Commit / License:** **32,764** | `2026-12-02` (`archived: false`) | **MIT**
- **What it does & why it's a trap:** Viral mass auto-application bot ("auto-applies to the jobs that match your resume, while you sleep"). After high-profile 2024–2025 LinkedIn enforcement and press backlash (The Verge, 404 Media, Business Insider documented spammy/inaccurate submissions), the repo shifted away from pure LinkedIn Easy Apply toward searching public feeds and launching automated Firefox windows to fill and submit company ATS forms—while monetizing residential-proxy affiliate links in its README.
- **Scraping/ban fragility:** **Tier 3 — Critical.** Unattended form auto-submission risks ATS spam flags, recruiter blacklisting, LinkedIn account bans if pointed at LinkedIn, and fabricated/hallucinated answers to legal/comp/visa questions submitted under your real identity.
- **Antigravity readiness:** Terminal bot monolith; philosophically incompatible with safe human-in-the-loop agent workflows.
- **Verdict:** **Skip (Broken/High-Risk)**

#### 2. `joeyism/linkedin_scraper` *(plus similar authenticated LinkedIn browser scrapers)*
- **GitHub URL:** https://github.com/joeyism/linkedin_scraper
- **Stars / Last Commit / License:** **4,733** | `2026-12-01` (`archived: false`) | **GPL-3.0**
- **What it does & why it's a trap:** Long-running Python library (rewritten in v3.0 from Selenium to async Playwright) for scraping LinkedIn profiles, companies, posts, and jobs via reused authenticated browser sessions. Despite a recent rewrite, it carries 144 open issues (including broken scraping reports), copyleft GPL-3.0 licensing, and requires logging in with a real LinkedIn account.
- **Scraping/ban fragility:** **Tier 2 — High personal account ban risk + high DOM churn.** LinkedIn detects Playwright automation and authenticated scraping patterns quickly. *(Note: [spinlud/py-linkedin-jobs-scraper](https://github.com/spinlud/py-linkedin-jobs-scraper), ★498, MIT, pushed `2026-12-07`, is cleaner and uses Patchright stealth Chromium, but its current v10 architecture likewise relies on signed-in Chrome profiles or `LI_AT_COOKIE` / `LI_RM_COOKIE`—still carrying Tier-2 LinkedIn account risk when `JobSpy`'s guest API or direct ATS APIs avoid login completely.)*
- **Antigravity readiness:** Raw Python Playwright library (no MCP, no skill).
- **Verdict:** **Skip (Broken/High-Risk)**

#### 3. `PaulMcInnis/JobFunnel`
- **GitHub URL:** https://github.com/PaulMcInnis/JobFunnel
- **Stars / Last Commit / License:** **2,202** | `2025-12-10` (**`archived: true`**) | **MIT**
- **What it does & why it's a trap:** Classic BeautifulSoup/requests multi-board scraper (Indeed, Glassdoor, LinkedIn, Monster) that still appears at the top of outdated blog posts and LLM training data. **Officially archived by its author**, whose README bluntly summarizes modern job scraping reality: static HTML board scraping is dead due to aggressive anti-bot defenses.
- **Scraping/ban fragility:** **100% broken** against 2026 job board anti-bot stacks.
- **Antigravity readiness:** Dead/archived CLI.
- **Verdict:** **Skip (Broken/High-Risk)**

#### 4. `Pickle-Pixel/ApplyPilot`
- **GitHub URL:** https://github.com/Pickle-Pixel/ApplyPilot
- **Stars / Last Commit / License:** **1,895** | `2026-03-08` (`archived: false`) | **AGPL-3.0**
- **What it does & why it's a trap:** Viral Feb 2026 autonomous browser-applying agent ("Applied to 1,000 jobs in 2 days. Fully autonomous.") that wraps `python-jobspy` + LLM form filling + unattended submission. Stalled with no commits for 9 months (since March 2026), 82 open issues, AGPL-3.0 license, and plagued by unauthorized scam clone domains (warning banner at top of README).
- **Scraping/ban fragility:** **Tier 3 — Critical.** Unmaintained autonomous spray-and-pray form bot with high risk of broken selectors, wasted/hallucinated applications, and account/ATS blocks.
- **Antigravity readiness:** Standalone Python CLI monolith.
- **Verdict:** **Skip (Broken/High-Risk)**

> **Other Historically Cited Dead Traps:**
> - `tomquirk/linkedin-api` *(unofficial Voyager REST API wrapper)* — **Deleted / HTTP 404 on GitHub as of `2026-12-07`** following LinkedIn's ongoing crackdown on unofficial API wrappers; do not rely on PyPI leftovers or unmaintained forks.
> - [MatthewChatham/glassdoor-review-scraper](https://github.com/MatthewChatham/glassdoor-review-scraper) (★193 | last default-branch commit `2021-01-07`, pushed `2024-07-15` | BSD-2-Clause) — Legacy Selenium scraper completely broken by modern Glassdoor Cloudflare/DOM protections despite showing up in search results.

---

## Fast-Start Borrowed Stack for Antigravity

Before writing a single line of scraper code, you can assemble ~85% of a production personal job-hunting stack in under 30 minutes using verified, zero-ban-risk open-source pieces:

1. **Workflow & Tailoring Skill:** Install [`career-ops-hq/career-ops`](https://github.com/career-ops-hq/career-ops) (`.antigravitycli/skills/career-ops/SKILL.md`) for CV scoring, tailored resume/cover-letter generation, STAR story bank, and markdown-first application state.
2. **Direct ATS + Big Tech Discovery MCP:** Install [`amikai/openings-mcp`](https://github.com/amikai/openings-mcp) (`brew install --cask amikai/tap/openings-mcp`) to search 41K+ Greenhouse/Lever/Ashby/Workday career sites + Google/Meta/Amazon/Apple directly.
3. **Broad Board Sweep MCP:** Add [`speedyapply/JobSpy`](https://github.com/speedyapply/JobSpy)'s first-party MCP (`uvx mcp-jobspy@latest`) for low-frequency LinkedIn guest + Indeed sweeps.
4. **Comp & Leveling Plugin:** Install [`Levels-fyi/levels-fyi-plugin`](https://github.com/Levels-fyi/levels-fyi-plugin) (`agy plugin install https://github.com/Levels-fyi/levels-fyi-plugin`) for verified salary bands, level equivalence, and offer comparison.
5. **Glassdoor Reviews (Low-Volume):** Connect [`HasData/glassdoor-mcp`](https://github.com/HasData/glassdoor-mcp) (100 free calls/month) only when shortlisting finalist companies.
6. **Optional Visual Tracker + Scheduled ATS Scanner:** Self-host [`Gsync/jobsync`](https://github.com/Gsync/jobsync) via Docker and attach its MCP server if you prefer a Kanban UI + Chrome extension over markdown tables.

---

## Build vs. Borrow Takeaways & Real Gaps Worth Building Yourself

### What You Should **Borrow** (Commodity — Do Not Build From Scratch)
- **ATS endpoint scrapers & schema normalization:** Solved cleanly by `kalil0321/ats-scrapers` (100+ platforms, MIT) and `amikai/openings-mcp` (41K+ companies, MIT).
- **LinkedIn guest / Indeed board scraping:** Solved by `speedyapply/JobSpy` (`mcp-jobspy`).
- **CV-to-JD scoring, tailored PDF/LaTeX drafting & basic pipeline state:** Solved by `career-ops-hq/career-ops` (native Antigravity skill).
- **Compensation & level-mapping data:** Solved by the official `Levels-fyi/levels-fyi-plugin` for Antigravity.
- **YC company directory tracking:** Solved by `yc-oss/api`.

### 5 Real Open-Source Gaps Worth Building Yourself

1. **Scheduled Target-Company Sniper & Freshness Diff Engine (High ROI, ~200 LOC):**
   - *The gap:* `JobSpy` and board aggregators drown you in reposted "ghost jobs" and 500-applicant stale listings, while `career-ops` only runs when invoked manually.
   - *What to build:* Wrap `kalil0321/ats-scrapers` + `yc-oss/api` inside a scheduled Antigravity automation/cron watching **your curated list of 50–200 dream companies** (plus new YC batches). Store `first_seen_at`, `last_seen_at`, and content hashes in SQLite so you detect **genuinely brand-new requisitions within hours of posting**, filter out recycled ghost jobs (>30 days unchanged), score strictly against your personal rubric (level, comp floor, domain, remote policy), and send a single concise daily digest of 9+/10 roles.
2. **Multi-Source Company Due-Diligence Synthesizer (Glassdoor + Levels.fyi + Reddit + HN + Hiring Velocity):**
   - *The gap:* No open-source repo fuses **quantitative hiring health** with **qualitative employee/interview sentiment**. Existing tools either only scrape jobs OR only pull single-site reviews.
   - *What to build:* An Antigravity skill that takes a target company name and synthesizes a 1-page dossier by combining: (a) live department hiring velocity & req churn from `kalil0321/ats-scrapers` snapshots, (b) comp bands & leveling from `Levels-fyi/levels-fyi-plugin`, (c) Glassdoor pros/cons via `HasData/glassdoor-mcp`, and (d) recent `r/ExperiencedDevs` / `r/cscareerquestions` / HN / layoff-news web search—explicitly flagging contradictions (e.g., high comp + surging engineering attrition or frequent req reposting).
3. **Zero-Ban-Risk Warm Referral Graph (Official LinkedIn Export + Gmail/Calendar Cross-Reference):**
   - *The gap:* Every LinkedIn networking/outreach MCP (`stickerdaniel/linkedin-mcp-server`) risks your LinkedIn account by automating your live browser session.
   - *What to build:* Ingest your **official ToS-compliant LinkedIn data archive (`Connections.csv`)** (downloaded once a month from LinkedIn Settings → Data Privacy) into a local SQLite index alongside your job pipeline. Whenever your ATS sniper detects a new opening at Company X, automatically surface 1st-degree connections currently or formerly at Company X (and recent Gmail/Calendar touchpoints) so you draft personalized warm referral messages with **0% account-ban risk**.
4. **Canonical Cross-Board Deduplication & Requisition Identity Resolution:**
   - *The gap:* The same role appears simultaneously on LinkedIn, Indeed, Greenhouse, and a company's custom career portal with slightly different titles ("Staff SWE, Core" vs. "Staff Software Engineer - Core Infrastructure") and different URLs, polluting trackers and causing duplicate applications.
   - *What to build:* A thin canonicalizer (wrapping `kalil0321/ats-scrapers`'s ATS requisition ID + company domain normalization + title/location fuzzy matching) that always resolves third-party board listings back to the **canonical direct ATS URL** before scoring or tracking.
5. **Email-Synced Application State Machine (Gmail → Local Pipeline Reconciliation):**
   - *The gap:* Manual Kanban boards (`career-ops` markdown, `JobSync`, spreadsheets) go stale the moment recruiter emails, OA links, interview invites, and automated rejections start arriving.
   - *What to build:* A small read-only Gmail reconciliation hook that scans for ATS notification domains (`greenhouse.io`, `lever.co`, `ashbyhq.com`, `myworkday.com`, `icims.com`) and recruiter threads, automatically updating application statuses (`Applied` → `OA` → `Screen` → `Onsite` → `Rejected`/`Offer`) and flagging stalled threads needing follow-ups—keeping human-in-the-loop control while eliminating tracker drudgery.
