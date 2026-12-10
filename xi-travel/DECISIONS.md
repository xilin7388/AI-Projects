# Architectural Decisions & Lessons Learned (`xi-travel`)

**Last Updated:** 2026-12-10T16:22:00-05:00
**Last Change:** Seeded initial decisions (§1–§7) and first-run lessons learned from v1.1 build handoff.

---

## Architectural Decisions

### Decision 1: Airbnb Only (v1)
- **Context:** Keeping v1 scoped to Airbnb keeps DOM extraction, bed-layout parsing, and checkout-price capture reliable and maintainable.
- **Consequence:** No Vrbo, hotel, or corporate-booking parsers in `/xi-travel`.

### Decision 2: Built-in `browser` Subagent + Pasted-URL Fallback
- **Context:** Airbnb blocks or rate-limits direct HTTP scraping and only shows accurate checkout totals (including cleaning/service fees) in an interactive browser session.
- **Consequence:** Use Antigravity's built-in `browser` subagent (`Model: "flash"`) for search and listing extraction; fall back cleanly to user-pasted Airbnb URLs whenever browser automation is unavailable or rate-limited. Never auto-book, message hosts, enter payment details, or bypass CAPTCHAs.

### Decision 3: One GPS Estimate per Listing, Reused Across N Targets
- **Context:** Users frequently want to evaluate stays relative to multiple anchor points (e.g., ski lodge + grocery store + friend's house, or wedding venue + airport).
- **Consequence:** Extract and reverse-geocode Airbnb's approximate map circle **once per listing**, persist it in the run's JSON state (`Est. GPS`), and loop routing over `targets[]`. Adding a new target later only re-runs the geo/routing pass and appends one column — zero Airbnb re-scraping.

### Decision 4: Free OSRM + Nominatim with Seasonal Road-Closure Guardrail
- **Context:** Avoid paid routing API keys while maintaining high accuracy. However, OSRM ignores winter/seasonal road closures in mountain regions.
- **Consequence:** Rate-limit Nominatim to ≤ 1 req/s with local caching, check OSRM routes against `scripts/seasonal_roads.json`, road-name heuristics (`Notch`, `Gap`, `Pass`, `Forest Rd`, `Class 4`, `Seasonal`), and average speed `< 20 mph`. When flagged in winter/mountain areas, re-route via a main-road waypoint, report the safe winter route as primary, and note the shortcut with a source.

### Decision 5: Ranking by Price per Person (Cheapest First)
- **Context:** Group trips optimize primarily for per-person cost among homes that actually fit the group's sleeping and distance constraints.
- **Consequence:** Sort the `Qualifying` tab by `Per Person (USD)` ascending, breaking ties by drive time to the primary target. Keep all non-qualifying homes in `Full Market Scan (All N)` with explicit fail reasons.

### Decision 6: No Scheduled Price Re-Checks
- **Context:** Airbnb prices fluctuate dynamically, and automated background scraping is fragile and unnecessary for planning snapshots.
- **Consequence:** Read checkout totals once per run; re-run `/xi-travel` when a fresh snapshot is needed.

### Decision 7: Canonical Repo Skill Placement
- **Context:** Personal reusable skills live in `AI-Projects/.agents/skills/<skill-name>/SKILL.md` for zero-config sync across Mac Desktop App, CLI, IDE, and Cloud Remote Agents.
- **Consequence:** All `/xi-travel` helper scripts live under `.agents/skills/xi-travel/scripts/` with standard-library Python only (zero external `pip` dependencies).

---

## Lessons from the First Run

| # | What Happened / Lesson | Rule Built Into `/xi-travel` |
| :---: | :--- | :--- |
| 1 | Initial bed cap was too strict, disqualifying 12 of 19 homes | Ask for the sleeping rule up front, show the pass/fail count, and offer one-step filter loosening (`"Loosen the bed rule to ≤ 4"`) |
| 2 | One listing's coordinates were briefly mixed up with another listing's | Bind every row's `Est. GPS` strictly to its own Airbnb room ID and validate inside the search bounding box |
| 3 | OSRM routed over a winter-closed road (`9.5 mi / 32 min` vs. actual `26.6 mi / ~59 min`) | Automatic seasonal road check (`seasonal_roads.json` + road-name keywords + `< 20 mph` average speed check) |
| 4 | Airbnb's `"Sleeps 10"` count wasn't realistic for solo sleepers who won't share beds | Separate **`Big Beds`** count + **`Sleeps` (practical)** column with explicit rationale in `Notes` |
| 5 | `"Guest favorite"` badges are marketing tags, not numerical ratings | Record exact score + review count (`4.94 (88)`) or `New / Unrated` only |
| 6 | Search-card nightly prices differed materially from real checkout totals | Always read the **checkout total** for exact dates from the listing's reserve panel |
