# xi-travel (`/xi-travel`)

General-purpose **Airbnb trip-planning & stay research skill** for any destination. Given travel dates, group size, optional sleeping/budget rules, and **one or more target locations** (ski lodge, wedding venue, beach, transit hub, friend's rental), `/xi-travel`:

1. Scans available Airbnb listings for the exact dates and guest count via the built-in `browser` subagent (or accepts a pasted list of Airbnb URLs).
2. Extracts real room-by-room bed layouts, practical sleeping capacity, exact checkout totals (not nightly card teasers), exact ratings + review counts, amenities, and cancellation deadlines.
3. Converts Airbnb's blurred map circle into **one GPS estimate per listing** (`Est. GPS` + `Near <road>, <town>`), then reuses that single point to compute **driving distance, drive time, compass direction, and Google Maps link to every target location** — with an automatic **seasonal road-closure check** for winter/mountain trips.
4. Writes a formatted 3-tab **Google Sheet** (`Search Logic & Methodology`, `Qualifying`, `Full Market Scan`) ranked by **price per person (cheapest first)**, with ties broken by drive time to the primary target.

---

## Executive Summary

- **Scope (v1.1):** Airbnb only · 1 to N target locations · one GPS estimate reused across all targets · seasonal road-closure guardrail · Google Sheet output ranked by price per person · no scheduled price re-checks.
- **Zero-API-key geo pipeline:** Uses OpenStreetMap Nominatim (rate-limited ≤ 1 req/s, locally cached) for geocoding/reverse-geocoding and OSRM for driving routes, with a straight-line × 1.3 fallback.
- **Fast follow-ups without re-scraping:** Adding a new target location, changing the primary target, loosening the bed cap, or tightening the max drive-time filter all run directly off stored listing JSON + `Est. GPS`.

---

## Component Registry

| Component | Path | Purpose |
| :--- | :--- | :--- |
| **Canonical Skill** | [`../.agents/skills/xi-travel/SKILL.md`](../.agents/skills/xi-travel/SKILL.md) | Slash-command `/xi-travel` workflow, guardrails, and follow-up commands |
| **Geo & Routing CLI** | [`../.agents/skills/xi-travel/scripts/geo.py`](../.agents/skills/xi-travel/scripts/geo.py) | Standard-library Python 3 CLI: Nominatim geocode/reverse, Airbnb coord extraction, OSRM multi-target routing, seasonal road check, recompute |
| **Seasonal Roads DB** | [`../.agents/skills/xi-travel/scripts/seasonal_roads.json`](../.agents/skills/xi-travel/scripts/seasonal_roads.json) | Extensible list of known seasonal/winter-closed roads + road-name keywords & speed thresholds |
| **Browser Extractor** | [`../.agents/skills/xi-travel/scripts/extract_listing.js`](../.agents/skills/xi-travel/scripts/extract_listing.js) | DOM extraction helper for Airbnb search cards and listing detail pages |
| **Sheet Writer CLI** | [`../.agents/skills/xi-travel/scripts/sheet_writer.py`](../.agents/skills/xi-travel/scripts/sheet_writer.py) | Builds 3-tab Google Sheet payloads (`=HYPERLINK` target cells, sorting, formatting) and writes via `gsheets` CLI |
| **Build Handoff** | [`./HANDOFF.md`](./HANDOFF.md) | Imported v1.1 spec, test plan, worked example summary, and readiness status |
| **Decision Log** | [`./DECISIONS.md`](./DECISIONS.md) | Architectural decisions and lessons learned from the first real run |

---

## Readiness Checklist

- [x] Project folder scaffolded (`README.md`, `HANDOFF.md`, `DECISIONS.md`)
- [x] Canonical skill authored at `.agents/skills/xi-travel/SKILL.md`
- [x] Zero-dependency helper scripts implemented (`geo.py`, `seasonal_roads.json`, `extract_listing.js`, `sheet_writer.py`)
- [x] Automated smoke tests passed for geo/routing, seasonal road detection, and sheet payload generation
- [ ] Live end-to-end test 1: Mountain winter trip, 1 target (seasonal road check)
- [ ] Live end-to-end test 2: City trip, 3 targets (`Nearest Target` + multi-column output)
- [ ] Live end-to-end test 3: Follow-up target addition without re-scraping
- [ ] Live end-to-end test 4: Pasted-URL fallback run + `--value-render-option FORMULA` verification

---

## Quick Usage

Invoke `/xi-travel` in chat with your destination, dates, group size, and target location(s):

> `/xi-travel Lake Tahoe, CA — Mar 6–8, 2027, 8 adults. Primary target: Heavenly Village. Also check distance to Safeway Stateline. Filter: ≤ 3 large beds, max 20 min drive to primary.`

Follow-up commands (zero re-scraping):
- `"Also check distance to <place>"` — geocodes `<place>` and appends a new target column from stored `Est. GPS`.
- `"Make <place> the primary"` — updates tie-breaking and summary focus.
- `"Loosen the bed rule to ≤ 4"` — recomputes `Qualifies` from stored bed counts.
- `"Only within 15 min of <target>"` — filters on stored drive times.
