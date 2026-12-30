---
name: xi-food-studio
description: Design and render 1080×1920 (9:16) Instagram Stories food posters, single-pic 3D floating cards, multi-pic tasting menu collages (2–6 photos), and 3D out-of-bounds Polaroid pop-out food collages from restaurant/dining photos. Supports optional parameterized --restaurant, --date, --dish, and --rating labels, uncropped full-frame preservation, menu-grounded dish guessing, and crisp glyph QA. Use whenever the user invokes /xi-food-studio or asks to make food Story posters, tasting menu collages, or 3D food photo edits.
---

# Xi Food Studio (`/xi-food-studio`)

Turn restaurant and dining photos into editorial **1080×1920 (9:16)** Instagram Stories posters, multi-course tasting collages, and 3D out-of-bounds Polaroid pop-outs.

## Core Guardrails
- **Preserve Full Frame by Default:** Never silently center-crop `3:4`, `4:3`, or `1:1` photos into `9:16`. Use `--fit contain` (100% original dish/plate visible over a softly blurred ambient backdrop) unless the user explicitly asks for full-bleed `--fit cover`.
- **Crisp Dividers:** For multi-photo full-bleed collages, use **`16–22px` white separation bars** on `1080px` width (avoid faint `4–8px` lines).
- **Menu-Grounded Captions:** When asked to guess dish names for a known restaurant, run `search_web` for the restaurant's current tasting menu first and match visually against the plating.
- **Glyph & Visual QA Gate:** Always inspect rendered images via `read_file` to verify zero cropped plate edges, zero distorted food textures, and zero dropped Unicode glyphs (use clean ASCII like `3 MICHELIN STARS` instead of `★` in `Courier New`).
- **Mobile-Friendly Delivery:** Display multiple generated images stacked directly inline (no carousel wrapper), with clickable `file://` links and full absolute paths in backticks.

## 1. Parameterized Single-Pic Food Posters (`scripts/food_poster.py`)

Four built-in templates (all text parameters optional — blank fields are cleanly omitted):
- `editorial` — Uncropped dish over ambient blur, top/bottom dark gradient scrim, italic serif restaurant header, monospace date/rating, hairline rule + dish sub-header.
- `michelin_card` — Uncropped dish with sleek floating frosted-cream tasting card docked cleanly at the bottom.
- `magazine_cover` — Editorial cover with thin hairline frame, centered serif masthead, issue date, bottom dish callout.
- `polaroid_stamp` — 3D tilted gallery Polaroid (uncropped photo window) over blurred macro backdrop.

```bash
python3 <SKILL_DIR>/scripts/food_poster.py \
  --input "<photo_path>" \
  --output "<output_1080x1920.jpg>" \
  --style editorial \
  --fit contain \
  --restaurant "Restaurant Name" \
  --date "Dec 26" \
  --dish "Optional dish or sub-header" \
  --rating "3 MICHELIN STARS"
```

## 2. Multi-Photo Food Collages (2–6 Photos)
- **4-Pic Tasting Menu Grid:** 2×2 full-bleed `1080×1920` with `18px` white separation bars + optional dark pill badge (*Tasting Menu*).
- **6-Pic Dinner Recap:** Wide top hero (e.g., cocktail cheers) + 2×2 middle tasting plates + wide bottom feast banner with `16px` white separation bars.
- **3D Out-of-Bounds Polaroid Pop-Out:** Invoke the `image-generator` subagent (Nano Banana) placing 1–3 tilted white Polaroid cards over a crisp full-bleed dining/cocktail backdrop so key dishes/subjects break slightly past the top white frame edge with soft drop shadows. Keep original dish colors, textures, and plating exact with zero invented text.
