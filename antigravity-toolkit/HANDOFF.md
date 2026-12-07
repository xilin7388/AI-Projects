# Project Handoff: `antigravity-toolkit` (Slash-Command Coaching, Marketplace Audit & 5-Vertical Open-Source Build-vs-Borrow Research)

**Last Updated:** 2026-12-07T17:44:00-05:00  
**Last Change:** Migrated sanitized slash-command coaching rule, Marketplace audit takeaways, and all 7 live-verified 5-vertical GitHub research reports into `xilin7388/AI-Projects/antigravity-toolkit/`.

---

## 1. Project Overview

`antigravity-toolkit` is the research, rules, and build-planning hub for turning Google Antigravity into a high-leverage personal and work assistant without wasting time rebuilding tools that already exist (or adopting dead/ban-risk scrapers).

It combines three completed workstreams:
1. **Proactive Slash-Command & Workflow Coaching Rule** (`rules/suggest_slash_commands.md`): A color-coded `always_on` global rule that coaches the user on Antigravity's built-in `/` commands (`/plan`, `/grill-me`, `/boost`, `/swarm`, `/teamwork`, `/run-workflow`, `/goal`, `/browser`, `/generative_ui`, `/automation`, `/schedule`, `/btw`, `/compact`, `/learn`, `/agy-customizations`, `/plugin`) and installed/Marketplace tools.
2. **Antigravity Marketplace Audit** (all 118 curated plugins as of `2026-12-07`: 90 third-party partners + 28 Google official): Separates truly free/zero-friction coding & non-coding plugins from free-tier credit/queue traps.
3. **5-Vertical Open-Source GitHub Research** (`research/`): Executed via a 7-agent `/swarm` (`travel`, `food`, `logistics`, `jobs`, `products`, `verifier`, `compiler`), auditing **146 distinct GitHub repositories** (**156 / 156 URLs live-verified HTTP 200 via `gh api`**) to establish what to **Use As-Is**, **Fork/Wrap as an Antigravity Skill/MCP**, **Mine for Architecture**, or **Skip (Trap)** — and isolating the **7 highest-leverage gaps actually worth building**.

---

## 2. Current State (What Is Already Done)

- **Global rules configured locally (machine-local `~/.gemini/config/rules/`):**
  - Created `suggest_slash_commands.md` (`trigger: always_on`) with purple (`[!IMPORTANT]`) and green (`[!TIP]`) callout styling and 7 color-coded category badges (🔵🟠🟡🟢⚪🟣🧩).
  - Fixed a silent bug in local `automations.md` (added missing YAML frontmatter `trigger: model_decision` so Antigravity stops discarding it).
  - A sanitized, portable copy of `suggest_slash_commands.md` is tracked here under [`rules/suggest_slash_commands.md`](./rules/suggest_slash_commands.md) for syncing to other machines (e.g., work workstation).
- **Antigravity Marketplace audited & initial plugin installed:**
  - Audited all **118** Marketplace plugins (90 partner + 28 official Google) across coding and non-coding verticals.
  - Installed **Elephant-Goldfish Model (`antigravity-plugins-official/plugin/egm`)** for unbiased fresh-eyes document/plan critique.
  - Noted existing local installed-but-disabled plugins worth toggling on when needed: `chrome-devtools-plugin`, `vercel-plugin`, `gemini-api`.
  - Evaluated top free non-coding candidates: **Keenable** (keyless web-to-Markdown MCP, 100k free reqs/mo authenticated, Accel-backed search infra — good for public personal research, skip for confidential work prompts), **Parallel** (keyless web fetch MCP), **Scientific Literature** (free Google official plugin), **Tavily** (1,000 free credits/mo, no card), **Granola** (bot-free meeting notes, ~25 free meetings), **Scriptivox** (~3 free files/day, 119 languages), **Notion** / **Any.do** / **Trello** / **Canva**.
- **5-Vertical GitHub Build-vs-Borrow Research completed & verified:**
  - All 5 deep-dive vertical reports live under [`research/verticals/`](./research/verticals/): `travel.md`, `food.md`, `logistics.md`, `jobs.md`, `products.md`.
  - Unified playbook compiled at [`research/MASTER_BUILD_VS_BORROW_GUIDE.md`](./research/MASTER_BUILD_VS_BORROW_GUIDE.md) (6,255 words, 135 distinct verified repos).
  - Full audit trail at [`research/verification.md`](./research/verification.md) (156/156 GitHub URLs HTTP 200; caught & remediated broken `Hawstein/mcp-server-reddit` in `food.md` before final sign-off).
- **Food & Dining deep dive started (next interactive exploration point):**
  - Inspected `omarshahine/restaurant-cli` and `mvanhorn/printing-press-library` (`table-reservation-goat` + `flipp` + `tabelog` + `tablecheck`).
  - No third-party GitHub CLIs/MCPs from the research reports have been installed on the local machine yet — ready to begin installing & testing in the next session.

---

## 3. Locked Design Decisions

Preserve these settled decisions unless the user explicitly asks to change them:

| Dimension | Locked Decision | Rationale |
| :--- | :--- | :--- |
| **Repo & privacy boundary** | Store all shareable research, handoffs, and sanitized rules in `AI-Projects/antigravity-toolkit/`; keep **zero** personal PII, email addresses, private Drive IDs, local `/Users/...` paths, API keys, or cookies in Git. | Matches `AI-Projects` monorepo conventions and keeps every doc safe to share or attach to Remote Agents. |
| **Skills placement** | Any new custom Antigravity skill built from this research goes in repo-root `.agents/skills/<skill-name>/SKILL.md` (not nested inside `antigravity-toolkit/`). | Antigravity scans `.agents/skills/` strictly 1 level deep from `.git` root across App, CLI, IDE, and Remote Agents. |
| **MCP context hygiene** | Keep only **3–5 active MCP servers** enabled simultaneously; use tool allowlists (`GOOGLE_MAPS_ENABLED_TOOLS`, `ENABLED_TOOLS`) or single-tool routers (`trvl` pattern). | Mounting 10–15 MCPs bloats `tools/list` by 20k–30k+ tokens, hurting latency and accuracy. |
| **Borrow before building** | Never write raw scrapers for Google Flights, Google Maps, Airbnb, public ATS boards (Greenhouse/Lever/Ashby/Workday), Michelin Guide, Tabelog, or YouTube transcripts. | 80–90% of acquisition is already solved by maintained MIT/Apache/BSD repos; custom code should target synthesis, entity resolution, and reconciliation. |
| **Account-ban & ToS safety floor** | Stick strictly to **Tier 0** (public JSON APIs, CSV datasets, official MCPs) and **Tier 1** (unauthenticated guest endpoints). Never enable Tier 2/3 personal-cookie scrapers, mass auto-appliers, Resy auto-snipers (`RESTAURANT_CLI_ENABLE_SNIPE`), or CAPTCHA/anti-bot bypasses (`RESTAURANT_CLI_ENABLE_SITE_AUTOMATION`). | Protects personal LinkedIn, Resy/Amex, and OpenTable accounts from permanent suspension and honors Antigravity safety guidelines. |
| **Coaching rule styling** | Use purple `> [!IMPORTANT]` for upfront workflow-changing commands (`/plan`, `/grill-me`, `/boost`, `/swarm`, `/teamwork`) and green `> [!TIP]` for lighter commands, with 7 color-coded category badges and high signal-to-noise restraint. | Visually distinct without cluttering routine turns. |

---

## 4. Critical 2026 Platform Constraints & Guardrails (Verified `2026-12-07`)

Any future agent installing or building tools from this repo **must** respect these verified late-2026 realities:

1. **Reddit's Late-2026 API & RSS Lockdown (March 2027 Sunset):**
   - Unauthenticated `.json`/API endpoints return `HTTP 403`; new public API/OAuth app signups closed **`2026-10-31`**; all public `.rss` feeds shut down **`2026-11-13`**; legacy public Data API ends **March 2027**.
   - **Rule:** Never adopt legacy Reddit scrapers (`URS`, `psaw`, `pmaw`, `Hawstein/mcp-server-reddit`, `namanxajmera/mcp-reddit`, or `reddit-mcp-buddy` without grandfathered keys). Use **`jordanburke/reddit-mcp-server`** (keyless Arctic Shift fallback), local **`ArthurHeitmann/arctic_shift`** `.zst` dumps in DuckDB, and **`mvanhorn/last30days-skill`** / web search for same-week threads.
2. **GitHub Stars & `pushed_at` Are Adversarial Signals:**
   - Always run the **60-Second Repo Vetting Checklist** (see [`REFERENCES.md`](./REFERENCES.md#2-60-second-open-source-scraper-vetting-checklist)): inspect actual code-directory commits (ignoring proxy-sponsor README edits and Dependabot) and root file trees (catching hollowed-out zero-code SEO funnels like `omkarcloud/google-maps-scraper` and `ScrapingBee/google-hotels-api`).
3. **Reservation Networks (Resy / OpenTable / Tock):**
   - None offer an open public consumer API. OpenTable sits behind Akamai Bot Manager; Tock behind Cloudflare; Resy enforces strict header/token checks (`412` on naive bots) and bans snipers.
   - **Rule:** For `omarshahine/restaurant-cli` or `table-reservation-goat`, enforce read-only availability / `RESTAURANT_CLI_DRY_RUN=1` + human-in-the-loop browser deep-link handoff (`bookUrl` / `prepare` mode only).
4. **Amazon & Post-Fakespot Reviews:**
   - Mozilla shut down Fakespot on **`2025-07-01`**; Amazon walled full `/product-reviews/` pagination behind login (leaving only top ~8–10 reviews + histogram + `"customers_say"` publicly visible via `omkarcloud/amazon-scraper`). Product trust must be triangulated cross-platform (Reddit + YouTube teardowns + Amazon histogram), not scraped from single-site Amazon review pages.
5. **LinkedIn & Job Boards:**
   - `tomquirk/linkedin-api` is deleted (**HTTP 404**). Authenticated Playwright/cookie scrapers and mass auto-appliers risk permanent bans and recruiter blacklisting. Use public ATS APIs (`kalil0321/ats-scrapers`, `amikai/openings-mcp`, `career-ops-hq/career-ops`) + unauthenticated `speedyapply/JobSpy` (`uvx mcp-jobspy@latest`) + official `Connections.csv` export for warm referrals.
6. **Global Rules YAML Frontmatter Requirement:**
   - Every `.md` file inside `~/.gemini/config/rules/` **must** start with YAML frontmatter declaring `trigger:` (`always_on | model_decision | glob | manual`). Missing or camelCase triggers cause Antigravity to silently discard the file.

---

## 5. Repo Integration & Multi-Machine Sync Strategy

1. **Attach this repo directly in Antigravity** (Desktop App, CLI, IDE, or Cloud Remote Agents) so `HANDOFF.md`, `REFERENCES.md`, and future `.agents/skills/` load automatically.
2. **Keep personal & work global rules synced cleanly:**
   - Copy [`rules/suggest_slash_commands.md`](./rules/suggest_slash_commands.md) into `~/.gemini/config/rules/suggest_slash_commands.md` on any workstation.
   - Audit `~/.gemini/config/rules/*.md` on each machine to confirm every file starts with valid YAML frontmatter.
3. **Keep secrets & local caches out of Git:**
   - Store API keys in local `.env` / OS keychain and local SQLite/DuckDB snapshots (e.g., Michelin CSV DB, Arctic Shift subreddit indexes, ATS job-freshness caches) in gitignored directories (`*.db`, `*.sqlite`, `*.duckdb`, `*cookies*.json`).

---

## 6. Recommended Next Steps / Roadmap

### Track A — Immediate Zero-Credential Exploration (Food & Dining Stack — User's Last Interest Point)
Install and test-drive the zero-login Food & Dining tools first:
1. **`ngshiheng/michelin-my-maps` local SQLite skill:** Pull `data/michelin_my_maps.csv` and wrap a tiny offline Antigravity skill (`.agents/skills/michelin-lookup/SKILL.md`) for instant filtering by city, neighborhood, cuisine, award tier, and price.
2. **`gosom/google-maps-scraper`** (Go binary + built-in MCP/Skill) — test Fast Mode local restaurant lookup & `-extra-reviews` without Google Cloud billing.
3. **`narumiruna/gurume`** (Tabelog FastMCP/CLI) — test Japan dining discovery.
4. **`flipp`** (from `mvanhorn/printing-press-library`) — test weekly local supermarket circulars by ZIP code.
5. *(Optional)* **`omarshahine/restaurant-cli`** — inspect with `RESTAURANT_CLI_DRY_RUN=1` strictly for Resy read-only availability / `earliest` queries and OpenTable `bookUrl` handoff (keeping sniping and site-automation flags disabled).

### Track B — Shared Core Foundation (Powers All 5 Verticals)
Wire up the shared 7-repo core (keeping active MCPs ≤ 5 at a time):
- `cablate/mcp-google-map` + `gosom/google-maps-scraper`
- `mvanhorn/last30days-skill` + `jordanburke/reddit-mcp-server` (+ selective `ArthurHeitmann/arctic_shift` DuckDB snapshots)
- `D4Vinci/Scrapling` + `unclecode/crawl4ai`

### Track C — Top 7 Custom Build Gaps (Build Only What GitHub Lacks)
Prioritized in [`research/MASTER_BUILD_VS_BORROW_GUIDE.md`](./research/MASTER_BUILD_VS_BORROW_GUIDE.md#part-b-top-7-highest-leverage-gaps-actually-worth-building-yourself):
1. **Post-Shutdown Reddit Consensus → Verified Google `place_id` / Product SKU Resolver** *(Travel, Food, Products)*
2. **Post-Fakespot Product Trust, "Silent Enshittification" & 3-Year TCO Skill** *(Consumer Products)*
3. **Autonomous Inbox-to-State Reconciliation Daemon** *(Travel booking changes + ATS recruiter email pipeline)*
4. **Personalized Multi-Currency Cash-vs-Points & FHR/Hotel CPP Evaluator** *(Travel — overlaying `borski/travel-hacking-toolkit`'s weekly JSON feeds)*
5. **Scheduled Target-Company ATS Ghost-Job Sniper + Zero-Ban Warm Referral Graph** *(Job Hunting — `kalil0321/ats-scrapers` + `Connections.csv`)*
6. **Multi-Source Local Events (`.ics`/MCP) & Editorial Dining Truth Aggregator** *(Logistics + Food — emptiest sub-verticals on GitHub)*
7. **Feasibility-Checking Multi-Modal Day Optimizer & Provenance Fallback Router** *(Logistics + Travel — `VROOM` + `api.transitous.org` + `cablate`)*

---

## 7. Copy-Paste Starter Prompts for Future Sessions

Use any of these in a fresh chat attached to `AI-Projects`:

- **Pick up Food & Dining installation:**
  > `Read antigravity-toolkit/HANDOFF.md. Let's execute Track A: build a tiny offline Michelin Guide lookup skill from ngshiheng/michelin-my-maps under .agents/skills/ and test-drive gosom/google-maps-scraper and flipp locally.`
- **Plan & build Gap #1 (Reddit Food/Travel Consensus Aggregator):**
  > `/plan /grill-me Read antigravity-toolkit/HANDOFF.md and antigravity-toolkit/research/verticals/food.md. Design Gap #1: a post-shutdown Reddit city-food consensus skill using Arctic Shift + jordanburke/reddit-mcp-server + Google Places entity resolution.`
- **Plan & build Gap #2 (Post-Fakespot Product Deep Research Skill):**
  > `/plan /grill-me Read antigravity-toolkit/HANDOFF.md and antigravity-toolkit/research/verticals/products.md. Design a thin Antigravity SKILL.md for consumer product due diligence combining last30days-skill, Arctic Shift, YouTube teardown transcripts, and 3-year TCO.`
- **Apply the coaching rule on a new workstation (e.g., Work):**
  > `Copy antigravity-toolkit/rules/suggest_slash_commands.md to ~/.gemini/config/rules/suggest_slash_commands.md and audit my existing ~/.gemini/config/rules/*.md files for missing YAML frontmatter.`
