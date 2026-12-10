# `/xi-travel` Skill — Project Handoff (v1.1)

**Last Updated:** 2026-12-10T16:22:00-05:00
**Last Change:** Imported v1.1 build handoff from shared Knowledge Share doc, adapted for personal Antigravity (`browser` subagent + `AI-Projects/.agents/skills/xi-travel/`), and implemented helper scripts.

---

## Overview & Locked Scope (v1.1)

`/xi-travel` is a general **Airbnb research skill** for any destination. Given travel dates, group size, optional sleeping/budget rules, and **one or more target locations**, it:

1. Scans Airbnb for every home matching the dates, guest count, and bounding box.
2. Reads each listing's real bed layout, practical sleeping capacity, real checkout total, and exact rating + review count.
3. Turns Airbnb's blurred map circle into **one GPS estimate per listing** (`Est. GPS` + `Near <road>, <town>`), then reuses that single point to measure **driving distance, time, and compass direction to every target location** (with a seasonal road-closure check in winter/mountain areas).
4. Writes a formatted 3-tab **Google Sheet** ranked by **price per person (cheapest first)**, with a methodology tab and a concise top-picks summary.

**Decisions locked for v1.1:**
- Airbnb only (no Vrbo/hotel parsers).
- Any number of target locations (1 to N); first target is primary.
- Rank qualifying homes by **price per person, cheapest first** (ties broken by drive time to primary target).
- No scheduled price re-checks (read once per run; re-run to refresh).

---

## Personal Antigravity Adaptation Notes

The original v1.1 handoff was authored in a desktop CLI environment using a local `mac-use` wrapper. For this personal repository (`AI-Projects`), the workflow is adapted cleanly while keeping 100% of the methodology and data model:

- **Skill location:** `.agents/skills/xi-travel/SKILL.md` (auto-discovered across Desktop App, CLI, IDE, and Cloud Remote Agents).
- **Browser automation:** Uses Antigravity's built-in **`browser` subagent** (with `Model: "flash"`) instead of external `mac-use`, plus a **pasted-URL fallback** when browser access is unavailable or the user already has candidate links.
- **Google Sheets output:** Uses the installed **`gsheets` CLI** plugin (`gsheets mutate create` / `gsheets mutate batch` / `gsheets mutate format`) via `scripts/sheet_writer.py`.
- **Privacy & repo hygiene:** Zero personal PII, private Drive/Sheet IDs, email addresses, or hardcoded local home paths.

---

## Worked Example Summary (First Run Reference)

| Setting | Reference Value |
| :--- | :--- |
| **Trip** | Killington / Plymouth, VT · Jan 22–24, 2027 · 10–12 guests |
| **Primary Target** | Vermont Route 100, Plymouth, VT (`43.53141, -72.73908`) |
| **Sleeping Filter** | `≤ 3` large beds → **8 of 19** homes qualified |
| **Sample Verified Routes** | Ledges Unit: `Near Vermont Route 100, Plymouth` (`4.2 mi / ~6 min N`, Google Maps: `4.1 mi / 5 min`) · Lake Rescue: `Near Slacks Pasture Road, Ludlow` (`6.9 mi / ~10 min S`) · Okemo-Killington Retreat: `26.6 mi / ~59 min W · winter route` (flagged OSRM shortcut over seasonal CCC Road: `9.5 mi / 32 min`) |

---

## Test Plan (v1.0 Verification)

1. **Mountain, winter, one target:** Re-run the Killington/Plymouth VT scenario. Confirm ≥ 15 listings are scanned and the seasonal check catches the closed-road shortcut (CCC Road).
2. **City, multiple targets:** 4 guests in a major city with 3 targets (venue, office, train station). Verify multi-column target headers, `Nearest Target` column, and seasonal road check staying off.
3. **Add a target afterwards:** Run `"also check distance to <place>"` on an existing scan JSON. Confirm only one target column is added from stored `Est. GPS` with zero Airbnb re-scraping.
4. **Pasted-URL fallback:** Provide 3–5 Airbnb URLs directly and verify end-to-end extraction, geo/routing, and sheet creation.
5. **Formula verification:** Read the generated sheet back with `gsheets readonly read ... --value-render-option FORMULA` and confirm every target cell contains a valid `=HYPERLINK(...)` formula.

---

## Estimated Quality Benchmarks

- **Distance accuracy:** ~95% within 10% of Google Maps on main roads; seasonal back roads depend on `seasonal_roads.json` (extensible over time) plus keyword/speed heuristics.
- **Listing coverage:** ~90% of available listings in the target area (padding the search bounding box by `~0.1°` catches edge listings).
