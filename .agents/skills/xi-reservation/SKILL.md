---
name: xi-reservation
description: >-
  Checks live restaurant reservation availability across multiple venues in
  parallel using browser workers (Resy, OpenTable, Tock, SevenRooms,
  TableCheck), extracts exact seating types and payment/deposit/cancellation
  terms (No CC, CC on file, Deposit, Prepaid), vets every candidate against the
  user's personal Taste Profile Index and Michelin Guide data ("would I actually
  want to eat here?"), runs a 60-day Google Maps recent review & rating audit
  (via xi-restaurant-scout's review_audit_workflow.py), and overlays personal
  Google Calendar obligations in private chat so the user can weigh schedule
  trade-offs. Use whenever the user invokes /xi-reservation or asks to check,
  compare, or vet restaurant reservation availability across one or more
  venues. Never auto-books, submits payment details, runs reservation snipers,
  or bypasses CAPTCHAs.
---

# Multi-Restaurant Reservation & Taste Vetting (`/xi-reservation`)

Fast, parallel, read-only restaurant reservation lookup that answers **both** questions in one pass:
1. **Can I get a good table on my terms?** — Live availability across Resy, OpenTable, Tock, SevenRooms, and TableCheck for the exact date window, party size, meal period, and seating type (e.g., `dining table only`), plus **cost/deposit/cancellation policy** (`No CC`, `CC on File`, `Deposit`, `Prepaid`) and sold-out release/walk-in intelligence.
2. **Would I actually want to eat here?** — Cross-checks every candidate against the user's personal Taste Profile Index (`~/.gemini/data/food_taste_index.json`, synced by `/xi-restaurant-scout`) and Michelin Guide CSV (`~/.cache/antigravity-toolkit/michelin_my_maps.csv`), runs a **last-60-day Google Maps review & rating audit** (reusing `/xi-restaurant-scout`'s `review_audit_workflow.py` for 60-day star averages, delta vs. overall rating, recent complaints/praise, and notable dishes), and assigns a grounded **`Taste Fit`** tier and rationale.

**Strict scope:** Dining reservations & personal dining fit only. **Do not include cocktail bar pairings** unless the user explicitly asks for bars.

## Helper Scripts

Resolve paths relative to this `SKILL.md`:
- [scripts/taste_matcher.py](./scripts/taste_matcher.py) — Zero-dependency Python 3 helper that matches candidate restaurant names against `~/.gemini/data/food_taste_index.json` (Saved status, categories, tiers, favorite items) and `~/.cache/antigravity-toolkit/michelin_my_maps.csv` (Stars, Bib Gourmand, Selected), and outputs the user's distilled `dining_dna` for `Taste Fit` scoring.
- [scripts/reservation_check_workflow.py](./scripts/reservation_check_workflow.py) — Reusable `run_workflow` script for **4+ restaurants** that fans out 2–4 capped parallel `browser` workers (`model="flash"`) with a strict JSON output schema (slots, exact seating labels, payment/deposit/cancel policy, and release cadence).
- **Reused from `/xi-restaurant-scout`:** [../xi-restaurant-scout/scripts/review_audit_workflow.py](../xi-restaurant-scout/scripts/review_audit_workflow.py) — Reusable `run_workflow` script that fans out 2–4 parallel `browser` workers (`model="flash"`) to pull chronological **Newest** Google Maps reviews from the last **60 days**, returning exact 60-day star averages, deltas vs. overall rating, star histograms, recurring praise/complaints, and notable dishes.

---

## Step 0: Clarify Parameters & Preflight

Before launching any browser workers, confirm all required parameters. **Never invent unspecified user preferences** (party size, meal period, seating preference):

- **Venues:** One or more restaurant names (and city, defaulting to the user's local city if obvious from context).
- **Date window:** Exact start and end dates (`YYYY-MM-DD`).
- **Party size:** Ask via `ask_question` if omitted.
- **Meal period:** Dinner (default if implied, or confirm when a venue serves lunch/brunch).
- **Prime-time window:** Default **6:00 PM – 8:30 PM** for dinner (overridable if the user specifies another window). Always highlight prime-time openings first while still listing early (e.g., 5:00 PM) and late (e.g., 9:00 PM+) slots in the full table.
- **Seating preference:** Default to **all seating, explicitly labeled** (`all_labeled`) — always show both **dining tables** (`Dining Room`, `Main Dining`, `Cellar`, `Indoor Window`) **and** **bar/counter seating** (`Bar Counter`, `Bar Seating`, `Chef's Counter`) by default, **clearly calling out bar seating** (e.g., `DR:` vs. `Bar:` or separate columns) so the user can weigh table vs. bar trade-offs at a glance. Exclude bar/counter slots *only* when the user explicitly requests `dining table only`.

### Taste Index Freshness Check (macOS)

If `/xi-restaurant-scout` is installed alongside this skill (`../xi-restaurant-scout/scripts/taste_index.py`), check freshness before matching:

```bash
python3 <skills-root>/xi-restaurant-scout/scripts/taste_index.py status
```

- If `"in_sync": false` on macOS, run `taste_index.py sync` first so newly added favorites are included.
- On Cloud Remote Agents without Apple Notes access, `scripts/taste_matcher.py` automatically loads `~/.gemini/data/food_taste_index.json` if present, or degrades cleanly without failing.

---

## Step 1: Taste Vetting & Platform Enrichment

Run these in parallel before (or alongside) browser fan-out:

1. **Match candidates against Taste Index & Michelin Guide:**
   ```bash
   python3 <skill-dir>/scripts/taste_matcher.py match \
     --venues "Venue A,Venue B,Venue C" \
     --city "New York"
   ```
   This returns:
   - Whether each venue is already **Saved** in the user's personal food list (with categories, tiers, and favorite dishes) or **Net-New**.
   - **Michelin Guide** award (`3 Stars`, `2 Stars`, `1 Star`, `Bib Gourmand`, `Selected Restaurants`), cuisine, price tier, and description if listed.
   - Distilled **`dining_dna`** (all-time anchors, Michelin anchors, core cuisines ranked, top vibe tags) to score **`Taste Fit`** (`High`, `Strong`, `Medium`, `Low`).

2. **Resolve booking platforms, menu highlights & release rules (`search_web`):**
   For each candidate venue, confirm:
   - Canonical booking platform & URL (**Resy**, **OpenTable**, **Tock**, **SevenRooms**, **TableCheck**, or direct widget).
   - Menu style, price tier, signature/must-order dishes, and vibe/craft level (to answer *"would I want to eat here?"* and spot dealbreakers like tourist-trap vibes or mandatory whole-dish pre-orders).
   - Booking release cadence (e.g., *"30 days ahead at 10 AM ET"*) and walk-in policy (critical when prime-time is sold out).

3. **Last-60-Day Google Maps Review & Rating Audit (`run_workflow`):**
   - For **non-US cities**, first run `python3 <skills-root>/xi-restaurant-scout/scripts/local_guides.py resolve --city "<city>"` to load the country's weighted local review platforms (e.g., **Wongnai** for Thailand, **Foody/Riviu** for Vietnam, **Tabelog** for Japan) and pass its `local_lang` code into `review_audit_workflow.py` so native-language reviews are weighted over English tourist hype (flagging & scoring down hype divergence).
   - Invoke `/xi-restaurant-scout`'s `scripts/review_audit_workflow.py` via `run_workflow` for the candidate venues (can run in parallel with Step 2, keeping total concurrent browser workers reasonable) to pull recent chronological **Newest** reviews beyond the 5-review anonymous cap:
   ```json
   {
     "venues": [
       {
         "name": "Example Restaurant",
         "maps_url": "https://www.google.com/maps/search/?api=1&query=Example+Restaurant+New+York+NY",
         "category": "Portuguese",
         "overall_rating": 4.6,
         "total_reviews": 850
       }
     ],
     "days": 60,
     "max_workers": 3,
     "max_reviews_per_venue": 60
   }
   ```
   - **What it returns:** `window_avg_stars` (60-day average), `delta_vs_overall` (recent trend vs. all-time rating), `window_review_count`, `star_counts` (5 down to 1), `top_praise`, `top_complaints` (quality/service drops), and `notable_dishes`.
   - **Concurrency & auth guardrails:** Keep `max_workers` clamped to `2–4`. If `auth_limited: true` is returned (Google Maps not signed in), report that clearly instead of guessing 60-day stats. Skip only if the user explicitly asks for a quick availability-only check without reviews.

---

## Step 2: Parallel Multi-Browser Availability Fan-Out

Choose the orchestration mode based on venue count:

| Venue Count | Orchestration Mode | Concurrency |
| :--- | :--- | :--- |
| **1–3 venues** | Direct parallel `invoke_subagent(TypeName="browser", Model="flash")` — 1 subagent per venue in the same turn | 1–3 parallel browser subagents |
| **4+ venues** | `run_workflow` with `ScriptPath: "<skill-dir>/scripts/reservation_check_workflow.py"` | 2–4 capped parallel browser workers (`max_workers`, clamped `<=4`) |

### What Every Browser Worker MUST Extract

1. **Date-by-date slots across the full window** (using direct URL parameters where supported, e.g., Resy `?date=YYYY-MM-DD&seats=N`, OpenTable date/covers query params, or the site's date picker):
   - Note whether the venue is **Closed**, **No availability / Notify only**, or has open slots.
   - Record every slot in the requested meal period with its **exact platform seating label** (`Dining Room`, `Main Dining`, `Cellar`, `Indoor Window`, `Chef's Counter`, `Bar Counter`, `Bar Seating`, `Patio`, etc.).
2. **Payment, Deposit & Cancellation Policy:**
   Inspect the venue's "Need to Know" / booking policy banner (or click one slot *only* to read the policy summary modal if needed — **never** submit, confirm, or enter payment details) and classify into one of:
   - `No CC` — free to book, no card required
   - `CC on File` — card hold with cancellation/no-show fee (capture `$amount/person` + cutoff, e.g., `<24h` or `<48h`)
   - `Deposit` — upfront deposit applied to the bill (`$amount/person` + refund cutoff)
   - `Prepaid` — ticketed / full menu paid upfront (`$amount/person`, e.g., Tock / tasting menus)
   - Also capture **special dining rules**: mandatory food order, prix-fixe/tasting-menu-only, minimum spend, time limits (e.g., 90-min seating), or advance pre-order items.
3. **Sold-out intelligence (when no prime-time slots exist):**
   - Release window, walk-in policy, and whether Resy Notify / Amex Global Dining Access (GDA) applies.

### Strict Browser Safety Guardrails

- **Read-only always:** Never click "Reserve", "Complete Reservation", "Pay", or enter payment/account credentials.
- **No CAPTCHA bypass:** If a platform presents a CAPTCHA, anti-bot gate, or mandatory login wall, stop immediately and report `blocked` or `auth_required`.
- **Verify against `BROWSER_HOST_FACTS`:** Always verify claimed availability and URLs against host-observed `visited_origins` and `blocked_origins` before presenting results.
- **Model default:** Always pass `Model: "flash"` to `browser` subagents unless the user explicitly asks for another model.

### `run_workflow` Args Format (4+ Venues)

```json
{
  "venues": [
    {
      "name": "GALO",
      "booking_url": "https://resy.com/cities/new-york-ny/venues/galo",
      "platform": "resy"
    }
  ],
  "start_date": "2026-12-08",
  "end_date": "2026-12-22",
  "party_size": 2,
  "meal_period": "dinner",
  "seating_filter": "all_labeled",
  "prime_start": "18:00",
  "prime_end": "20:30",
  "max_workers": 3
}
```

---

## Step 3: Private Calendar Obligations Check (`gcalendar`)

- **When to run:** Automatically whenever the requested date range is **≤ 14 days** (or whenever the user asks for any range), read the user's Google Calendar via the `gcalendar` skill/CLI across `[start_date, end_date]`.
- **How to display:** Include a **`Calendar Obligations`** column directly inside the **private chat** date-by-date availability table showing any evening/overlapping events (time + title) for each date so the user can immediately decide whether to keep or move an obligation.
- **Strict Privacy Boundary:** Calendar obligations are for **private chat ONLY**. If the user asks to export a shareable Google Sheet, Google Doc, PDF, or summary for friends, **completely strip** the `Calendar Obligations` column and personal `Taste Fit` / Apple Notes details.

---

## Step 4: Output Checklist (Chat Response)

Present results cleanly in this order:

1. **Quick Verdict — Top Picks (Taste Fit × Prime-Time Availability):**
   Rank the best options combining `Taste Fit` and prime-time (`6:00 PM – 8:30 PM`, or user's window) openings, noting any calendar conflict on that night.
2. **Venue Vetting & Booking Terms Summary Table:**
   For each venue, include:
   - Venue name + clickable **Booking Link** (Resy/OpenTable/Tock/etc.) + clickable **Google Maps Link** (`https://www.google.com/maps/search/?api=1&query=...`)
   - **Status & Michelin:** `Saved` vs. `Net-New` + Michelin badge (if any)
   - **60-Day Reviews & Ratings:** `60d avg ★` (`n` reviews, `delta vs. overall ★`), star trend/red flags, and 1–3 notable dishes from the last 60 days *(or note `auth_limited` if Google Maps wasn't signed in)*
   - **Taste Fit:** `High / Strong / Medium / Low` + concise 1-line rationale grounded in `dining_dna`, 60-day review signal, & menu/vibe (plus watch-outs)
   - **Payment / Cancel Policy:** `No CC` / `CC on File ($X/pp <24h)` / `Deposit` / `Prepaid` + any mandatory food/tasting-menu rules
   - **Card / Perks Flag (brief):** Note if Resy (Amex Global Dining Access / Resy credit eligible) or 4x dining card applies when helpful.
3. **Full Date-by-Date Availability Matrix:**
   Columns: `Date` | `<Venue 1>` | `<Venue 2>` | ... | `Calendar Obligations` (private chat only).
   - Bold prime-time slots (default **6:00 PM – 8:30 PM**).
   - **Include bar/counter seating by default and explicitly call it out** (e.g., clearly label `DR:` / `Cellar:` vs. `Bar:`, or split into dedicated columns) — hide bar slots only when the user explicitly asked for `dining table only`.
   - Mark `Closed` or `None` explicitly.
4. **Sold-Out Fallbacks (if applicable):**
   For venues with zero prime-time tables, list release cadence + walk-in / bar policy in 1 concise bullet.
5. **No bar pairings:** Do not add cocktail bar recommendations unless the user explicitly asks.
