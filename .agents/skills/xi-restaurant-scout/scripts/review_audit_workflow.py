# ruff: noqa: F821
"""
Reusable 60-day (or N-day) Google Maps deep review audit workflow for `run_workflow`.

Runs 2-4 parallel `browser` agents (model="flash") on a shortlist of finalists
discovered by `place_scout.py` (Fast Mode), sorts each venue's Google Maps reviews
by Newest, collects ratings & themes within the target day window, and aggregates
the results into a ranked JSON payload.

Expected `Args` dict:
  {
    "venues": [
      {
        "name": "Venue Name",
        "maps_url": "https://www.google.com/maps/search/?api=1&query=...",
        "category": "Optional category",
        "overall_rating": 4.6,
        "total_reviews": 1200
      }
    ],
    "days": 60,                   # optional, default 60
    "max_workers": 3,             # optional, clamped to 1..4 (avoid rate limits)
    "max_reviews_per_venue": 60,  # optional, scroll cap per venue
    "local_lang": "th",           # optional ISO code/name for non-US language weighting
    "today": "YYYY-MM-DD"         # optional, defaults to current local date
  }
"""

import datetime
import json
import math

venues = args.get("venues") or []
if not venues:
    raise ValueError("Args['venues'] must be a non-empty list of venue objects.")

days = int(args.get("days", 60))
max_workers = max(1, min(4, int(args.get("max_workers", 3))))
max_reviews = max(10, min(120, int(args.get("max_reviews_per_venue", 60))))
today_str = args.get("today") or datetime.date.today().isoformat()
local_lang = (args.get("local_lang") or "").strip() or None

# Convert day window into human-readable Google Maps relative-date cutoff guidance
approx_months = max(1, round(days / 30))
cutoff_hint = (
    f"Stop scrolling once reviews are older than ~{days} days "
    f"(keep 'hours ago', 'days ago', 'weeks ago', and up to '{approx_months} months ago'; "
    f"stop at '{approx_months + 1} months ago' or older)."
)

# Split venues into balanced batches (at most `max_workers` parallel browser agents)
worker_count = min(max_workers, len(venues))
batches = [[] for _ in range(worker_count)]
for idx, v in enumerate(venues):
    batches[idx % worker_count].append(v)

BATCH_SCHEMA = {
    "type": "object",
    "properties": {
        "batch_status": {
            "type": "string",
            "enum": ["ok", "auth_limited", "partial"],
        },
        "venues": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "status": {
                        "type": "string",
                        "enum": ["ok", "auth_limited", "not_found", "error"],
                    },
                    "overall_rating": {"type": ["number", "null"]},
                    "total_reviews": {"type": ["integer", "null"]},
                    "window_review_count": {"type": "integer"},
                    "window_avg_stars": {"type": ["number", "null"]},
                    "star_counts": {
                        "type": "object",
                        "properties": {
                            "5": {"type": "integer"},
                            "4": {"type": "integer"},
                            "3": {"type": "integer"},
                            "2": {"type": "integer"},
                            "1": {"type": "integer"},
                        },
                        "required": ["5", "4", "3", "2", "1"],
                    },
                    "top_praise": {"type": "array", "items": {"type": "string"}},
                    "top_complaints": {"type": "array", "items": {"type": "string"}},
                    "notable_dishes": {"type": "array", "items": {"type": "string"}},
                    "local_lang_review_count": {"type": ["integer", "null"]},
                    "local_lang_avg_stars": {"type": ["number", "null"]},
                    "english_review_count": {"type": ["integer", "null"]},
                    "english_avg_stars": {"type": ["number", "null"]},
                    "local_signal_note": {"type": ["string", "null"]},
                    "notes": {"type": "string"},
                },
                "required": [
                    "name",
                    "status",
                    "window_review_count",
                    "window_avg_stars",
                    "star_counts",
                    "top_praise",
                    "top_complaints",
                    "notable_dishes",
                    "notes",
                ],
            },
        },
    },
    "required": ["batch_status", "venues"],
}


def build_batch_prompt(batch_idx, batch_venues):
    lines = []
    for i, v in enumerate(batch_venues, 1):
        lines.append(f"{i}. {v['name']} — {v['maps_url']}")
    venue_block = "\n".join(lines)
    lang_instruction = ""
    if local_lang and local_lang.lower() != "en":
        lang_instruction = f"""
8. LOCAL-LANGUAGE SPLIT (Target local_lang='{local_lang}'): For each in-window review, detect whether it was written in the local language '{local_lang}' (including reviews marked "Translated by Google" from that language) vs. English. Populate local_lang_review_count, local_lang_avg_stars, english_review_count, english_avg_stars, and a concise local_signal_note flagging if local reviews diverge from English tourist reviews."""
    return f"""Collect Google Maps reviews from the last {days} days (today is {today_str}) for these {len(batch_venues)} venue(s):

{venue_block}

Instructions for EACH venue:
1. Open the URL. If a search list appears, click the matching venue. Open the Reviews tab.
2. Click "Sort" and select "Newest".
3. AUTH CHECK: On the first venue, if Google Maps hides the "Sort" button or caps reviews at <=5 because the browser is not signed in, do NOT retry in a loop — return batch_status="auth_limited" and mark remaining venues status="auth_limited" with note "Google Maps requires a signed-in browser session to sort by Newest and paginate past 5 reviews."
4. Otherwise, scroll the reviews container until you hit reviews older than {days} days (cap at {max_reviews} reviews per venue). {cutoff_hint}
5. Use JS DOM evaluation to extract each in-window review's star rating (1-5), relative date string, and snippet text. Compute exact window_review_count, window_avg_stars (rounded to 2 decimals), and star_counts (5 down to 1).
6. Summarize 2-3 concise recurring praise points, 1-2 recurring complaints (especially recent quality/service drops), and 1-3 notable dishes mentioned in recent reviews.
7. If a single venue fails to load or cannot be found, mark that venue status="not_found" or "error" and continue with the remaining venues so the batch still succeeds.{lang_instruction}

Call your finish tool with the structured JSON matching the schema."""


phase(f"Audit Last-{days}-Day Reviews ({len(venues)} venues across {worker_count} browser workers)")
log(f"Launching {worker_count} parallel browser worker(s) for {len(venues)} venue(s) (window={days}d, cap={max_reviews}/venue)")

batch_results = await parallel(
    list(enumerate(batches)),
    lambda pair: agent(
        prompt=build_batch_prompt(pair[0], pair[1]),
        type_name="browser",
        model="flash",
        role=f"Review Auditor {pair[0] + 1}/{worker_count}",
        schema=BATCH_SCHEMA,
    ),
)

phase("Aggregate & Rank Results")

# Map input metadata by lowercased name for enrichment
meta_by_name = {v["name"].strip().lower(): v for v in venues}
merged = []
auth_limited_any = False

for br in batch_results:
    if br.get("batch_status") == "auth_limited":
        auth_limited_any = True
    for item in br.get("venues", []):
        if item.get("status") == "auth_limited":
            auth_limited_any = True
        orig = meta_by_name.get(item["name"].strip().lower(), {})
        overall = item.get("overall_rating")
        if overall is None:
            overall = orig.get("overall_rating")
        total_rev = item.get("total_reviews")
        if total_rev is None:
            total_rev = orig.get("total_reviews")
        win_avg = item.get("window_avg_stars")
        delta = (
            round(win_avg - overall, 2)
            if (win_avg is not None and overall is not None)
            else None
        )

        # Optional local-language weighting & anti-hype divergence detection
        loc_cnt = item.get("local_lang_review_count")
        loc_avg = item.get("local_lang_avg_stars")
        eng_cnt = item.get("english_review_count")
        eng_avg = item.get("english_avg_stars")
        loc_share_pct = None
        hype_flag = False
        local_weighted = win_avg

        if local_lang and local_lang.lower() != "en" and item["window_review_count"] > 0:
            if loc_cnt is not None:
                loc_share_pct = round(100.0 * loc_cnt / item["window_review_count"], 1)
            penalty = 0.0
            if loc_share_pct is not None and loc_share_pct < 20.0:
                hype_flag = True
                penalty += 0.35
            if loc_avg is not None and eng_avg is not None and (eng_avg - loc_avg) >= 0.40:
                hype_flag = True
                penalty += min(0.60, (eng_avg - loc_avg) * 0.65)
            if loc_avg is not None and eng_avg is not None:
                base_w = 0.75 * loc_avg + 0.25 * eng_avg
                local_weighted = round(max(1.0, base_w - penalty), 2)
            elif loc_avg is not None:
                local_weighted = round(max(1.0, loc_avg - penalty), 2)
            elif win_avg is not None:
                local_weighted = round(max(1.0, win_avg - penalty), 2)

        merged.append(
            {
                "name": orig.get("name", item["name"]),
                "category": orig.get("category"),
                "maps_url": orig.get("maps_url"),
                "status": item["status"],
                "overall_rating": overall,
                "total_reviews": total_rev,
                "window_days": days,
                "window_review_count": item["window_review_count"],
                "window_avg_stars": win_avg,
                "delta_vs_overall": delta,
                "low_sample": item["window_review_count"] < 5,
                "local_lang": local_lang,
                "local_lang_review_count": loc_cnt,
                "local_lang_avg_stars": loc_avg,
                "english_review_count": eng_cnt,
                "english_avg_stars": eng_avg,
                "local_review_share_pct": loc_share_pct,
                "hype_divergence_flag": hype_flag,
                "local_weighted_stars": local_weighted,
                "local_signal_note": item.get("local_signal_note"),
                "star_counts": item["star_counts"],
                "top_praise": item["top_praise"],
                "top_complaints": item["top_complaints"],
                "notable_dishes": item["notable_dishes"],
                "notes": item["notes"],
            }
        )

# Sort: valid ok venues first by local_weighted_stars (if local_lang set) or window_avg_stars desc
merged.sort(
    key=lambda x: (
        x["status"] != "ok",
        -(
            (x["local_weighted_stars"] if local_lang and local_lang.lower() != "en" else x["window_avg_stars"])
            if (x["local_weighted_stars"] is not None or x["window_avg_stars"] is not None)
            else -1.0
        ),
        -x["window_review_count"],
    )
)

ok_count = sum(1 for m in merged if m["status"] == "ok")
log(f"Completed: {ok_count}/{len(merged)} venues audited (auth_limited={auth_limited_any})")
for m in merged:
    if m["status"] == "ok":
        d_str = f"{m['delta_vs_overall']:+.2f}" if m["delta_vs_overall"] is not None else "n/a"
        log(
            f"  {m['name']}: {m['window_avg_stars']}★ (n={m['window_review_count']}, "
            f"overall={m['overall_rating']}★, delta={d_str})"
        )
    else:
        log(f"  {m['name']}: [{m['status']}] {m['notes']}")

output = {
    "today": today_str,
    "window_days": days,
    "local_lang": local_lang,
    "auth_limited": auth_limited_any,
    "venues_audited": ok_count,
    "venues_total": len(merged),
    "results": merged,
}
print(json.dumps(output, indent=2, ensure_ascii=False))
