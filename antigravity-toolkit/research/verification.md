# Swarm Verification Audit Summary — 5-Vertical Open-Source GitHub Research

**Audit Date:** `2026-12-07`  
**Verification Method:**
- Live authenticated GitHub REST API (`gh api repos/<owner>/<repo>` + default-branch `/commits/<default_branch>`) across **100% of cited GitHub URLs** (**156** URL citations across **146** distinct repositories, plus **11** unlinked `owner/repo` mentions).
- Forensic source/README/commit/license inspections on high-risk claims (gutted README-only repos, sponsor-README zombies, `NOASSERTION` licenses, native Antigravity plugins/skills, live CI failure issues, and route/script counts).
- Independent web-search verification of critical 2025–2026 platform cutoffs (Reddit's `2026-09-30` RSS/Data API shutdown schedule; Mozilla Fakespot's `2025-07-01` shutdown).

---

## Vertical Verification Scorecard

| Vertical | Report File | GitHub URLs Verified | Star / Date / License / Archived Accuracy | Required Sections Complete | Issues Found & Resolved | Status |
|---|---|---:|---|---|---|---|
| **Travel** | `verticals/travel.md` | **39 / 39** (HTTP 200) | Exact match (0% drift, 0 mislabeled repos) | Yes (12 core + 11 niche + 11 trap repos + fragility + AGY readiness + 5 gaps) | None — clean on first pass | **PASS** |
| **Food & Dining** | `verticals/food.md` | **32 / 32** (HTTP 200) | Exact match (0% drift, 0 mislabeled repos) | Yes (12 core + 6 niche + 9 trap repos + fragility + AGY readiness + 4 gaps) | **1 critical + 1 minor fixed** (see below) | **PASS** |
| **Logistics & Planning** | `verticals/logistics.md` | **33 / 33** (HTTP 200) | Exact match (≤1 live star drift on `dawarich`) | Yes (12 core + 13 companions + 7 trap repos + friction/fragility + AGY readiness + 4 gaps) | None — clean on first pass | **PASS** |
| **Job Hunting** | `verticals/jobs.md` | **22 / 22** (HTTP 200; plus `tomquirk/linkedin-api` accurately flagged HTTP 404) | Exact match (≤2 live stars drift on `career-ops`/`ai-job-search`) | Yes (12 core + 2 watchlist + 4-tier ban-risk matrix + 6 trap repos + AGY readiness + 5 gaps) | None — clean on first pass | **PASS** |
| **Consumer Products** | `verticals/products.md` | **30 / 30** (HTTP 200) | Exact match (≤1 live star drift on `last30days-skill`/`firecrawl`) | Yes (12 core + companions + 11 trap repos + fragility + AGY readiness + 5 gaps) | None — clean on first pass | **PASS** |
| **TOTAL** | 5 reports | **156 / 156** (**146** distinct repos) | **0** 404s, **0** fabricated repos, **0** >20% star errors | **5 / 5** complete | **1 remediation cycle completed** | **ALL PASS** |

---

## Remediation Log

### `verticals/food.md`
1. **Critical — Broken/Outdated Reddit Ingestion Guidance (Fixed):** The initial draft recommended `Hawstein/mcp-server-reddit` (last commit `2026-06-10`) as a Top-12 pick and advised relying on unauthenticated public Reddit reads, official Reddit RSS feeds, or new OAuth script credentials. Source inspection of `Hawstein/mcp-server-reddit/src/mcp_server_reddit/server.py` confirmed it calls unauthenticated `redditwarp.SYNC.Client()` with no OAuth and no archive fallback — broken under Reddit's mid-2026 HTTP 403 lockdown on unauthenticated API/JSON, `2026-10-31` closure of new public API signups, `2026-11-13` shutdown of public RSS feeds, and upcoming March 2027 legacy Data API sunset.
   - **Resolution:** Replaced `Hawstein/mcp-server-reddit` with `jordanburke/reddit-mcp-server` (★363, MIT, `2026-11-27`) + `ArthurHeitmann/arctic_shift` (★2,024, `2026-11-14`) + web-search grounding for recent threads, moved `Hawstein/mcp-server-reddit` into the Traps section, and added an explicit Reddit 2026 lockdown callout.
2. **Minor — `JosephLai241/URS` Commit-History Precision (Fixed):** Tightened commit-history wording so it matches verified git history (`urs/` core code stopped `2023-05-06`, merged as `v3.4.0` on `2023-05-08`; May 2023 had GIF/Dependabot/CI tweaks through `2023-05-25`; every 2025–2026 commit is funding/proxy-sponsor README churn), aligning cleanly with `verticals/products.md`.

---

## Forensic Spot-Checks Confirmed

Key high-signal factual claims across the research were independently verified via `gh api` file/commit/issue endpoints and web search:
- **Reddit 2026 Lockdown:** Confirmed `2026-09-30` announcement, `2026-10-31` end of new API keys, `2026-11-13` RSS shutdown, `2027-01-12` registration enforcement, March 2027 public Data API sunset.
- **Mozilla Fakespot Shutdown:** Confirmed Firefox Review Checker ended `2025-06-10` and standalone Fakespot shut down `2025-07-01`.
- **Google Maps `platform-ai` Deprecation:** Confirmed repo archived `2026-08-18` with README warning that the npm package stopped working `2026-07-01`.
- **`omkarcloud/*` Split Pattern (Nuanced Verification):** Verified that `omkarcloud/google-maps-scraper` (★4,028) and `omkarcloud/tripadvisor-scraper` (★214) are genuinely **gutted of all source code** (marketing funnels only), whereas `omkarcloud/amazon-scraper` (★290, in `products.md`) and `omkarcloud/glassdoor-scraper` (★3, in `jobs.md`) **do contain real Python/`curl_cffi`/Bottle server code** (and `amazon/products.py` explicitly documents Amazon's signed-in review pagination wall).
- **Sponsor-README Zombies & README-Only Bait:** Confirmed `ScrapingBee/google-hotels-api` contains only `README.md`; `tducret/amazon-scraper-python` (last code `2020-10-13`, Oct/Nov 2026 commits are adding & reverting a RapidProxy banner); `datavorous/yars` (last code `2024-11-16`, Aug 2026 commits are sponsorship README edits); `langchain-ai/open_deep_research` (archived, 2026 commits purely Dependabot).
- **Native Antigravity & MCP Readiness:** Verified `.antigravitycli/skills/career-ops/SKILL.md` in `career-ops-hq/career-ops`, `agy plugin install` instructions in `Levels-fyi/levels-fyi-plugin`, `mcp/` first-party server in `speedyapply/JobSpy`, 410-tool `/mcp` addon in `liketrek/TREK`, `/api/v1/mcp` controller in `Freika/dawarich`, `skills/last30days/SKILL.md` + `mcp/` + `gemini-extension.json` in `mvanhorn/last30days-skill`, `agent-skill/` in `D4Vinci/Scrapling`, 48 skills in `borski/travel-hacking-toolkit`, 256 `.js` + 249 `.json` extractors in `KDE/kitinerary`, and live canary/probe issues (`punitarani/fli#287`, `MikkoParkkola/trvl#944`).
- **Non-SPDX / `NOASSERTION` Licenses:** Directly inspected `LICENSE`/`COPYING` files for `openfoodfacts/openfoodfacts-python` (MIT), `foursquare/foursquare-places-mcp` (Apache-2.0), `MikkoParkkola/trvl` (PolyForm Noncommercial 1.0.0), `LetsFG/LetsFG` (MIT client), `scrapfly/scrapfly-scrapers` (NPOSL-3.0), `rishilahoti/ashby-job-scraper` (MIT + Commons Clause v1.0), `eventschedule/eventschedule` (AAL), `valhalla/valhalla` (MIT), and `opentripplanner/OpenTripPlanner` (LGPL-3.0). All reported accurately.

---

## Cross-Vertical Overlap Audit

Only **8 of 146** distinct repositories appear in more than one vertical — all legitimate shared infrastructure or cross-cutting traps with zero contradictory verdicts:

| Shared Repo | Verticals | Consistent Role / Verdict |
|---|---|---|
| `gosom/google-maps-scraper` (★8,669 · MIT) | `travel`, `food` | **Use As-Is** — shared bulk Google Maps POI & deep-review MCP/skill |
| `cablate/mcp-google-map` (★509 · MIT) | `food`, `logistics` | **Use As-Is** — shared official Google Maps Platform Places/Routes MCP + CLI + 3 Skills |
| `jordanburke/reddit-mcp-server` (★363 · MIT) | `travel`, `food`, `products` | **Use As-Is / Fork-Wrap** — shared keyless Reddit MCP surviving Nov 2026 shutdown via Arctic Shift |
| `ArthurHeitmann/arctic_shift` (★2,024 · None) | `travel`, `food`, `products` | **Fork/Wrap / Local Archive** — shared multi-year Reddit corpus insulating against March 2027 cutoff |
| `omkarcloud/google-maps-scraper` (★4,028 · MIT) | `travel`, `food` | **Skip (Trap)** — hollowed-out zero-code marketing funnel |
| `JosephLai241/URS` (★1,049 · MIT) | `food`, `products` | **Skip (Trap)** — sponsor-README zombie (code frozen May 2023) |
| `modelcontextprotocol/servers-archived` (★304 · MIT) | `food`, `logistics` | **Skip (Trap)** — archived May 2025 reference Google Maps MCP |
| `googlemaps/platform-ai` (★104 · Apache-2.0) | `food`, `logistics` | **Skip (Trap)** — archived Aug 2026 (`gmp-code-assist` npm shut down Jul 2026) |

---

## Master Guide Compilation Verification

- **Document:** `research/MASTER_BUILD_VS_BORROW_GUIDE.md` (**6,255 words**, 9 structured tables, **180** GitHub URL mentions across **135** distinct repositories).
- **Citation & Metric Integrity:** All 180 GitHub URL mentions cross-checked programmatically against the 5 verified vertical reports and live `gh api` — **0** unverified/altered URLs and **0** star/date/license mismatches.
- **Privacy & Shareability Scrub:** Regex scan + manual review confirmed **zero PII** (no personal addresses, emails, phone numbers, private Drive IDs, or personal trip/account details).
- **Status:** **PASS**
