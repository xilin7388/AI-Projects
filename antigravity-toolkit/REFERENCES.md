# Technical References: Antigravity Toolkit & 5-Vertical Research

**Last Verified:** 2026-12-07

Curated official Antigravity documentation, the 60-second open-source scraper vetting checklist, verified late-2026 platform shift trackers, and Marketplace audit notes supporting `antigravity-toolkit`.

---

## 1. Official Antigravity Documentation

| Topic | URL | Why It Matters Here |
| :--- | :--- | :--- |
| **Slash Commands Overview** | https://antigravity.google/docs/slash-commands | Authoritative matrix of all built-in `/` commands across App, CLI, and IDE extensions. |
| **Rules** | https://antigravity.google/docs/rules | Global (`~/.gemini/config/rules/*.md`) vs. directory rules (`AGENTS.md` / `GEMINI.md`), mandatory YAML frontmatter (`always_on`, `model_decision`, `glob`, `manual`), and 20,000-token rules budget. |
| **Marketplace & Plugins** | https://antigravity.google/docs/marketplace | Full live catalog of curated Google & Partner plugins (118 total as of `2026-12-07`: 90 partner, 28 Google official) and `antigravity://` deep links. |
| **Agent Skills** | https://antigravity.google/docs/skills | Progressive disclosure, `.agents/skills/<name>/SKILL.md` format, and size/token budgets. |
| **Build Plugins** | https://antigravity.google/docs/build-plugins | Packaging skills, rules, agents, MCP configs, and hooks into reusable plugins (`plugin.json`). |
| **Swarm & Multi-Agent** | https://antigravity.google/docs/swarm | Choosing between `/swarm`, `/teamwork`, `/boost`, `/run-workflow`, and subagents. |
| **MCP Servers** | https://antigravity.google/docs/mcp | Connecting external stdio/Streamable HTTP MCP servers via `mcp_config.json`. |
| **Commands Cheat Sheet** | https://antigravity.google/docs/cheatsheet | Single-page reference for shortcuts, CLI flags, and customization paths. |

---

## 2. 60-Second Open-Source Scraper Vetting Checklist

Before installing, wrapping, or forking any scraper/MCP repo found on GitHub, verify all five items:

1. **Check `archived` and code-directory commits, NOT `pushed_at`:** Inspect the latest commit touching `src/` or core code. Ignore proxy-sponsor README banners (`Swiftproxy`, `RapidProxy`, `MangoProxy`) and automated Dependabot bumps that make 2020–2024 zombies look active.
2. **Open the root file tree:** Confirm real source code exists and isn't a zero-code SEO funnel (`omkarcloud/google-maps-scraper`, `omkarcloud/tripadvisor-scraper`, `ScrapingBee/google-hotels-api`) or a thin wrapper around a metered commercial backend (`oxylabs/*`).
3. **Read `LICENSE` directly when GitHub API returns `NOASSERTION`:** Catch non-commercial, copyleft, or unlicensed terms early (PolyForm NC, NPOSL-3.0, Commons Clause, AGPL-3.0, GPL-3.0, or unlicensed).
4. **Classify the auth/account boundary (Tiers 0–3):**
   - **Tier 0:** Public JSON APIs / static CSVs / official MCPs (zero account risk).
   - **Tier 1:** Unauthenticated public/guest endpoints (IP rate-limiting only).
   - **Tier 2:** Personal cookies / signed-in browser sessions (high account-ban risk — avoid on primary accounts).
   - **Tier 3:** Unattended mass auto-appliers / high-frequency reservation snipers (critical ban & reputation risk — avoid completely).
5. **Check for a first-party remote MCP first:** Before building or wrapping a third-party scraper, verify whether the service already ships an official MCP (`seats.aero/mcp`, `mcp.levels.fyi`, `mapbox/mcp-server`, `Yelp/yelp-mcp`, `uvx mcp-jobspy@latest`).

---

## 3. Verified Late-2026 Platform Shift Trackers

| Platform / Ecosystem | Verified Change (as of `2026-12-07`) | Practical Impact & Surviving Pattern |
| :--- | :--- | :--- |
| **Reddit** | Announced `2026-09-30`: mid-2026 `HTTP 403` on unauthenticated `.json`/API → `2026-10-31` end of new public API/OAuth signups → `2026-11-13` public RSS shutdown → `2027-01-12` legacy key registration enforcement → **March 2027** public Data API sunset. | Use `jordanburke/reddit-mcp-server` (keyless Arctic Shift fallback), local `ArthurHeitmann/arctic_shift` `.zst` dumps in DuckDB, and `mvanhorn/last30days-skill` / web search for same-week threads. |
| **Amazon & Fakespot** | Mozilla retired Firefox Review Checker (`2025-06-10`) and shut down **Fakespot** (`2025-07-01`). Amazon gated full `/product-reviews/` pagination behind customer login. | Unauthenticated scrapers (`omkarcloud/amazon-scraper`) only see top ~8–10 reviews + histogram + `"customers_say"`. Triangulate trust cross-platform instead. |
| **Google Maps Official MCPs** | `modelcontextprotocol/servers-archived` (archived `2025-05-28`) and `googlemaps/platform-ai` (npm stopped `2026-07-01`, repo archived `2026-08-18`). | Use `cablate/mcp-google-map` (official Google Maps Platform APIs, MIT) + `gosom/google-maps-scraper` (bulk/deep reviews, MIT). |
| **Resy / OpenTable / Tock** | No official public consumer APIs; OpenTable uses Akamai Bot Manager, Tock uses Cloudflare, Resy throws `412` on naive bots and suspends snipers. | Use read-only availability / `RESTAURANT_CLI_DRY_RUN=1` + human-in-the-loop browser deep-links (`bookUrl` / `prepare` mode). |
| **LinkedIn** | `tomquirk/linkedin-api` deleted (`HTTP 404`); strict §8.2 enforcement against authenticated scrapers and mass auto-apply bots. | Use public ATS APIs (`kalil0321/ats-scrapers`, `amikai/openings-mcp`, `career-ops-hq/career-ops`), unauthenticated `speedyapply/JobSpy`, and official `Connections.csv` export. |

---

## 4. Antigravity Marketplace Audit Summary (`2026-12-07`)

Snapshot of the live Antigravity Marketplace (**118 plugins**: **90 third-party partners** + **28 official Google**):

- **Zero-account, 100% free non-coding highlights:**
  - **Elephant-Goldfish Model** (`antigravity-plugins-official/plugin/egm`) — unbiased fresh-eyes document & strategy critique *(installed)*.
  - **Scientific Literature** (`antigravity-plugins-official/plugin/scientific-literature`) — peer-reviewed studies, clinical trials & preprints.
  - **Keenable** (`antigravity-plugins-partners/plugin/keenable`) — keyless AI-native web search & clean Markdown reader (100k free reqs/mo authenticated; Accel-backed search infra — best for public personal queries, avoid for confidential work prompts).
  - **Parallel** (`antigravity-plugins-partners/plugin/parallel`) — keyless hosted web search & page fetch MCP.
- **High-signal free-tier partner plugins:**
  - **Tavily** (1,000 free credits/mo, no card) · **Superpowers** (`obra/superpowers`, ~332k★ MIT, watch token burn on tiny tasks) · **Context7** (~65k★, ~1,000 reqs/mo free cap) · **Granola** (bot-free meeting notes, ~25 free meetings) · **Scriptivox** (~3 free files/day, 119 languages) · **Notion** / **Any.do** / **Trello** / **Canva** / **Cloudflare** / **CodeRabbit** / **VirusTotal** (500 non-commercial checks/day) / **CourtListener** (~125 reqs/day).
- **Free-tier traps to be cautious of:**
  - **invideo** (aggressive credit burn on small edits), **Kling AI** (severe free/non-subscription render queues), **Mobbin** (tightly gated free tier, max 3 collections), **Levels.fyi** MCP (leans toward paid/enterprise tiers), **Dropbox** (2 GB free storage cap).

---

## 5. Research Artifacts Index

- [Master Build-vs-Borrow Guide](./research/MASTER_BUILD_VS_BORROW_GUIDE.md)
- [Verification & Forensic Audit Log](./research/verification.md)
- [Travel Vertical Deep Dive](./research/verticals/travel.md)
- [Food & Dining Vertical Deep Dive](./research/verticals/food.md)
- [Logistics & Planning Vertical Deep Dive](./research/verticals/logistics.md)
- [Job Hunting Vertical Deep Dive](./research/verticals/jobs.md)
- [Consumer Product Deep Research Vertical Deep Dive](./research/verticals/products.md)
