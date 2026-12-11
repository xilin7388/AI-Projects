---
name: xi-flights
description: Researches live cash and points/award flights (Google Flights + PointsYeah / Seats.aero across Amex MR, Chase UR, and Bilt Rewards transfer partners) with JFK/LGA home-airport defaults, long-haul Economy + Business side-by-side comparisons, and optional positioning-flight sweet spots, then renders a clean full-width inline Generative UI HTML comparison table with clickable booking links, multi-row leg/layover schedules, all points options, points earned, and overall scores. Use whenever researching, searching, or comparing flight options, or when invoked via /xi-flights.
---

# Flight Research & Comparison Table (`/xi-flights`)

End-to-end flight & award research plus inline Generative UI comparison table rendering.

## Modes

- **Mode 1 — Full Search + Table (default):** User asks to find, search, or compare flights for a route/dates. Run live cash + award lookups, score the top options, and render the inline HTML comparison widget.
- **Mode 2 — Format-Only Table:** User already pasted or provided flight options and just wants them ranked and rendered. Skip live browsing and go straight to Step 4.

---

## Default Preferences (Override Whenever User Specifies Otherwise)

1. **Home Origin Airports:** **`JFK` & `LGA` only** — avoid `EWR` unless explicitly requested.
2. **Cabin Class Strategy:**
   - **Long-haul (>6h flight time):** Compare **Economy + Business** side-by-side (cash + points).
   - **Short-haul (≤6h):** **Economy** only, unless the user asks for Business/First.
3. **Stops & Positioning Flights:**
   - **Nonstop or 1-stop max** (avoid 2+ stops unless no reasonable 1-stop exists).
   - **Positioning flights** (e.g., via `BOS`, `IAD`, `ORD`, `YYZ`): Only flag if they save **≥30%** vs. `JFK`/`LGA` or unlock lie-flat Business class that is unavailable from `JFK`/`LGA`.
4. **Points Ecosystems & Card Strategy:**
   - Always check Cash plus the user's active transferable currencies from personal rules (**Amex Membership Rewards**, **Chase Ultimate Rewards**, **Bilt Rewards**), overlapping 1:1 transfer partners (Aeroplan, Flying Blue, Avios, Virgin Atlantic, Turkish Miles&Smiles, Cathay, Alaska, JAL, etc.), and active transfer bonuses.
   - Factor in card-earning & trip-protection trade-offs (e.g., direct-flight multiplier vs. one-way trip-delay coverage vs. portal multiplier) when picking the recommended payment method and computing the `Points earned` row.

---

## Step-by-Step Workflow (Mode 1)

### Step 1: Cash Baseline & Live Schedules (Google Flights)
- Delegate to the `browser` subagent to search **Google Flights** for the requested route/dates (default origin `JFK,LGA`, max 1 stop).
- Extract real, live data only — never fabricate prices, schedules, or flight numbers:
  - Airline, flight number(s), cabin, aircraft (when shown)
  - Exact departure & arrival timestamps with explicit calendar dates
  - Layover airport(s), layover duration(s), and total travel time
  - Cash price (specify one-way vs. round-trip) and direct booking/Google Flights URL

### Step 2: Award Availability (PointsYeah / Seats.aero)
- Delegate to the `browser` subagent (can run in parallel with Step 1) to check free award availability on **PointsYeah** and/or **Seats.aero** for the same dates and cabins:
  - Filter/verify transfer paths from **Amex MR**, **Chase UR**, and **Bilt Rewards**.
  - Record mileage cost, cash taxes/surcharges, booking program (e.g., `Bilt → M&S`, `Amex/Chase/Bilt → Aeroplan`), and cabin/operating carrier.
  - For long-haul routes, check whether a positioning hub saves ≥30% or unlocks lie-flat Business.
- **Auth / Anti-Bot Guardrail:** Never bypass CAPTCHAs or login walls. If a site requires sign-in or hits a bot check, report that cleanly and proceed with the remaining live sources (or ask the user if they want to log in).

### Step 3: Score & Rank Candidates (0.0 – 10.0)
Rank all vetted options **highest → lowest** overall score, balancing:
- **Value (¢/pt or cash competitiveness):** Compare award redemptions against the live cash baseline (noting fuel surcharges).
- **Schedule & Comfort:** Nonstop vs. clean 1-stop, total travel time, reasonable layover window (neither too tight nor overly long), aircraft/hard product.
- **Payment & Protection Fit:** Net points earned on the best card, plus trip-insurance fit (especially for one-way vs. round-trip itineraries).

### Step 4: Render Inline Generative UI HTML Widget
Always present the final comparison as an **inline Generative UI HTML artifact** rather than a cramped Markdown table:

1. Read [references/table_template.html](references/table_template.html) for the exact markup and theme variables.
2. Save the populated self-contained `.html` file in the conversation's artifact directory with `ArtifactMetadata: { UserFacing: true, RequestFeedback: false }` and embed it inline with `<agent-embed src="file:///.../flight_table.html"></agent-embed>`.
3. Follow every formatting rule strictly:
   - **Theme & Layout:** Tailwind CDN (`https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js`), flush `<body class="bg-transparent text-[var(--foreground)] antialiased p-0 m-0">`, **semantic theme variables only** (`--foreground`, `--muted-foreground`, `--card`, `--card-border`, `--primary`, `--link`, `--success`, `--warning`, `--error`), and `w-full table-fixed border-collapse text-left` with `<colgroup>` widths **`21%`, `27%`, `25%`, `8%`, `19%`** and `break-words`.
   - **Column 1 — `Flight` (`21%`):**
     - Line 1: Clickable airline link (`Airline ↗`) to buy/search that flight.
     - Line 2 (muted): `(Recommended payment method) · <span class="font-mono">Flight #</span> Cabin`.
   - **Column 2 — `Schedule & Stop` (`27%`):**
     - Line 1: `Mon DD (Day) H:MMa/p ORG`
     - Line 2 (indented `pl-3`, `--primary` semibold): `↳ Xh YYm in HUB` (or `↳ Nonstop`).
     - Line 3: `Mon DD (Day) H:MMa/p DST · XXh YYm` — always explicit arrival date & day of week (**never** `+1`).
   - **Column 3 — `Cost (All Points)` (`25%`):**
     - Line 1 (bold): Primary recommended payment cost (e.g., `Bilt 130k + ~$250` or `Cash ~$1,084`).
     - Line 2 (muted): All other currencies (`Amex MR`, `Chase UR`, `Bilt Rewards`, `Cash`); clearly note `0` where no partner award space exists.
     - Line 3 (`text-xs text-[var(--muted-foreground)] mt-0.5`): `Points earned: ~X.Xk <Card>`.
   - **Column 4 — `Score` (`8%`, centered):**
     - Pill badge out of `10`: `>= 8.5` (`--success`), `8.0–8.4` (`--primary`), `7.0–7.9` (`--warning`), `< 7.0` (`--error`).
   - **Column 5 — `Why` (`19%`):**
     - One crisp, scannable sentence covering value (¢/pt), aircraft/comfort, timing, and key trade-offs.
4. Keep prose around the embed brief: a 1–2 line top pick takeaway plus any positioning-flight or transfer-bonus callout.

---

## Guardrails

- Never auto-book flights, enter payment details, or bypass CAPTCHAs/login walls.
- Never fabricate fares, award space, or flight numbers; clearly mark any unavailable or unverified legs.
- Keep outputs shareable and free of personal PII.
