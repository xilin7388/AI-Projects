"""
Reusable parallel multi-restaurant reservation availability workflow for `run_workflow`.

Runs 2-4 parallel `browser` agents (model="flash") across 4+ restaurants on
Resy, OpenTable, Tock, SevenRooms, or TableCheck to extract:
  - Date-by-date availability slots with exact platform seating labels
  - Prime-time vs off-peak classification
  - Payment / deposit / cancellation policy (no_cc, cc_on_file, deposit, prepaid)
  - Release cadence & walk-in policy when sold out

Strictly READ-ONLY: never clicks Reserve/Confirm, never enters payment details,
and never bypasses CAPTCHAs or login walls.

Expected `Args` dict:
  {
    "venues": [
      {
        "name": "GALO",
        "booking_url": "https://resy.com/cities/new-york-ny/venues/galo",
        "platform": "resy"
      }
    ],
    "start_date": "2026-12-08",          # YYYY-MM-DD
    "end_date": "2026-12-22",            # YYYY-MM-DD (inclusive)
    "party_size": 2,                     # int
    "meal_period": "dinner",             # dinner | lunch | brunch | all
    "seating_filter": "all_labeled",     # all_labeled (default) | dining_table_only | counter_ok | outdoor_ok
    "prime_start": "18:00",              # 24h HH:MM, default 18:00
    "prime_end": "20:30",                # 24h HH:MM, default 20:30
    "max_workers": 3                     # clamped to 1..4
  }
"""

import json

venues = args.get("venues") or []
if not venues:
    raise ValueError("Args['venues'] must be a non-empty list of venue objects.")

start_date = args.get("start_date")
end_date = args.get("end_date")
if not start_date or not end_date:
    raise ValueError("Args['start_date'] and Args['end_date'] (YYYY-MM-DD) are required.")

party_size = int(args.get("party_size", 2))
meal_period = str(args.get("meal_period", "dinner")).lower()
seating_filter = str(args.get("seating_filter", "all_labeled")).lower()
prime_start = str(args.get("prime_start", "18:00"))
prime_end = str(args.get("prime_end", "20:30"))
max_workers = max(1, min(4, int(args.get("max_workers", 3))))

worker_count = min(max_workers, len(venues))
batches = [[] for _ in range(worker_count)]
for idx, venue in enumerate(venues):
    batches[idx % worker_count].append(venue)

BATCH_SCHEMA = {
    "type": "object",
    "properties": {
        "venues": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "platform": {"type": "string"},
                    "final_url": {"type": "string"},
                    "status": {
                        "type": "string",
                        "enum": ["ok", "blocked", "auth_required", "not_found", "error"],
                    },
                    "booking_policy": {
                        "type": "object",
                        "properties": {
                            "cost_type": {
                                "type": "string",
                                "enum": [
                                    "no_cc",
                                    "cc_on_file",
                                    "deposit",
                                    "prepaid",
                                    "unknown",
                                ],
                            },
                            "amount_per_person": {"type": ["string", "null"]},
                            "cancel_cutoff": {"type": ["string", "null"]},
                            "special_notes": {"type": ["string", "null"]},
                        },
                        "required": [
                            "cost_type",
                            "amount_per_person",
                            "cancel_cutoff",
                            "special_notes",
                        ],
                    },
                    "release_info": {
                        "type": "object",
                        "properties": {
                            "advance_window": {"type": ["string", "null"]},
                            "walk_in_policy": {"type": ["string", "null"]},
                        },
                        "required": ["advance_window", "walk_in_policy"],
                    },
                    "dates": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "date": {"type": "string"},
                                "day_status": {
                                    "type": "string",
                                    "enum": ["available", "none", "closed", "error"],
                                },
                                "slots": {
                                    "type": "array",
                                    "items": {
                                        "type": "object",
                                        "properties": {
                                            "time": {"type": "string"},
                                            "seating_type": {"type": "string"},
                                            "is_prime_time": {"type": "boolean"},
                                            "matches_seating_filter": {
                                                "type": "boolean"
                                            },
                                        },
                                        "required": [
                                            "time",
                                            "seating_type",
                                            "is_prime_time",
                                            "matches_seating_filter",
                                        ],
                                    },
                                },
                            },
                            "required": ["date", "day_status", "slots"],
                        },
                    },
                    "notes": {"type": "string"},
                },
                "required": [
                    "name",
                    "platform",
                    "final_url",
                    "status",
                    "booking_policy",
                    "release_info",
                    "dates",
                    "notes",
                ],
            },
        }
    },
    "required": ["venues"],
}


def build_batch_prompt(batch_idx, batch_venues):
    lines = []
    for i, v in enumerate(batch_venues, 1):
        plat = v.get("platform", "unknown")
        url = v.get("booking_url", "")
        lines.append(f"{i}. {v['name']} (platform: {plat}) — {url}")
    venue_block = "\n".join(lines)

    return f"""Perform a READ-ONLY reservation availability check for these {len(batch_venues)} restaurant(s):

{venue_block}

Search parameters:
- Date range: {start_date} through {end_date} (inclusive)
- Party size: {party_size} guests
- Meal period: {meal_period} (for dinner, include slots at 5:00 PM or later)
- Prime-time window: {prime_start} to {prime_end} (24h local time)
- Seating preference: {seating_filter}
  - If 'all_labeled' (default): mark matches_seating_filter=true for BOTH dining tables AND bar/counter seating, and always preserve the exact seating_type label so bar seating can be explicitly called out in the final output.
  - If 'dining_table_only': mark matches_seating_filter=true ONLY for seated dining tables (e.g., Dining Room, Main Dining, Cellar, Indoor Window Table) and false for Bar, Bar Counter, Bar Seating, Counter, Lounge.
  - Still record all open slots with their exact platform seating_type label so nothing is missed.

Instructions for EACH venue:
1. Navigate to the booking_url. For Resy, you can speed up date checks using `?date=YYYY-MM-DD&seats={party_size}`.
2. For every date from {start_date} through {end_date}:
   - Record day_status ('available', 'none', or 'closed').
   - Record every available slot in the target meal_period with exact time (e.g., "7:30 PM"), exact seating_type label, is_prime_time, and matches_seating_filter.
3. Extract booking_policy from the venue's "Need to Know" / policy section (cost_type: no_cc, cc_on_file, deposit, prepaid, or unknown; amount_per_person; cancel_cutoff; special_notes like mandatory food order, tasting-menu-only, or minimum spend).
4. Extract release_info (advance booking window and walk-in policy) if shown on the page.
5. STRICT GUARDRAILS:
   - NEVER click Reserve/Confirm/Pay or submit any booking or payment info.
   - NEVER solve or bypass a CAPTCHA, anti-bot challenge, or login wall. If gated, immediately mark that venue status="blocked" or "auth_required" and move to the next venue.

Call your finish tool with structured JSON matching the schema."""


phase(
    f"Check Availability ({len(venues)} venues, {start_date} to {end_date}, {worker_count} browser workers)"
)
log(
    f"Launching {worker_count} parallel browser worker(s) for {len(venues)} venue(s) "
    f"(party={party_size}, meal={meal_period}, seating={seating_filter})"
)

batch_results = await parallel(
    list(enumerate(batches)),
    lambda pair: agent(
        prompt=build_batch_prompt(pair[0], pair[1]),
        type_name="browser",
        model="flash",
        role=f"Reservation Checker {pair[0] + 1}/{worker_count}",
        schema=BATCH_SCHEMA,
    ),
)

phase("Aggregate & Rank Availability")

merged = []
for br in batch_results:
    for item in br.get("venues", []):
        matching_total = 0
        matching_prime = 0
        for d in item.get("dates", []):
            for s in d.get("slots", []):
                if s.get("matches_seating_filter"):
                    matching_total += 1
                    if s.get("is_prime_time"):
                        matching_prime += 1
        item["matching_slot_count"] = matching_total
        item["matching_prime_slot_count"] = matching_prime
        merged.append(item)

merged.sort(
    key=lambda x: (
        x.get("status") != "ok",
        -x.get("matching_prime_slot_count", 0),
        -x.get("matching_slot_count", 0),
    )
)

ok_count = sum(1 for m in merged if m.get("status") == "ok")
log(f"Completed: {ok_count}/{len(merged)} venues checked successfully")
for m in merged:
    log(
        f"  {m['name']} [{m['status']}]: "
        f"prime_matching={m['matching_prime_slot_count']}, "
        f"total_matching={m['matching_slot_count']}, "
        f"policy={m.get('booking_policy', {}).get('cost_type')}"
    )

output = {
    "start_date": start_date,
    "end_date": end_date,
    "party_size": party_size,
    "meal_period": meal_period,
    "seating_filter": seating_filter,
    "prime_window": f"{prime_start}-{prime_end}",
    "venues_ok": ok_count,
    "venues_total": len(merged),
    "results": merged,
}
print(json.dumps(output, indent=2, ensure_ascii=False))
