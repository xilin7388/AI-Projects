---
name: xi-food-studio
description: Design and render 1080×1920 (9:16) Instagram Stories food & dining visuals in **2D** (uncropped parameterized posters, general 3-photo cascading tasting-flight collage, 4-pic & 6-pic full-bleed grids) and **3D** (hero subject-lift floating dishes/plates & out-of-bounds Polaroid pop-outs). Supports optional --restaurant, --date, --dish, and --rating labels, menu-grounded dish guessing, and strict glyph/frame QA. Use whenever invoking /xi-food-studio or requesting 2D/3D food posters or tasting collages.
---

# Xi Food Studio (`/xi-food-studio`) — 2D & 3D

Single unified skill covering **both 2D deterministic layouts** and **3D subject-lift AI renders** for **1080×1920 (9:16)** Instagram Stories.

## Core Guardrails
- **Preserve Full Frame by Default:** Never silently center-crop `3:4`, `4:3`, or `1:1` photos into `9:16`. Use `--fit contain` (100% original dish/plate visible over a softly blurred ambient backdrop) unless the user explicitly asks for full-bleed `--fit cover`.
- **Crisp Dividers:** For multi-photo full-bleed collages, use **`16–22px` white separation bars** on `1080px` width (avoid faint `4–8px` lines).
- **Menu-Grounded Captions:** When guessing dish names for a known restaurant, run `search_web` for the restaurant's current tasting menu first and match visually against the plating.
- **Glyph & Visual QA Gate:** Always inspect rendered images via `read_file` to verify zero cropped plate edges, zero distorted food textures, and zero dropped Unicode glyphs (use clean ASCII like `3 MICHELIN STARS` instead of `★` in `Courier New`).
- **Mobile-Friendly Delivery:** Display multiple generated images stacked directly inline (no carousel wrapper), with clickable `file://` links and full absolute paths in backticks.

---

## Mode 1: **2D** Posters & General Collages (ImageMagick, Fast & Exact)

### 1A. Parameterized Single-Pic Food Posters (`scripts/food_poster.py`)
Four templates (all text parameters optional — blank fields are cleanly omitted):
- `editorial` — Uncropped dish over ambient blur, top/bottom dark gradient scrim, italic serif restaurant header, monospace date/rating, hairline rule + dish sub-header.
- `michelin_card` — Uncropped dish with sleek floating frosted-cream tasting card docked cleanly at the bottom.
- `magazine_cover` — Editorial cover with thin hairline frame, centered serif masthead, issue date, bottom dish callout.
- `polaroid_stamp` — Tilted gallery Polaroid (uncropped photo window) over blurred macro backdrop.
- `zoomed_out` — Full uncropped dish/plate scaled down (~68–76% width) with generous warm alabaster/cream (`#F4F0EA`) studio breathing room on all 4 sides and calm bottom margin for optional text.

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

### 1B. General Multi-Photo Collages (2–6 Photos)
- **3-Photo Cascading Tasting Flight (`tasting_flight`):** General reusable 2D collage option (works for **any** 3 photos — not 3D-only!). Three staggered tilted white Polaroid cards (top-left, middle-right, bottom-left) over warm cream linen (`#f3efe9`) with soft directional drop shadows and optional title/date label in the open top-right corner.
- **4-Pic Tasting Menu Grid:** 2×2 full-bleed `1080×1920` with `18px` white separation bars + optional dark pill badge (*Tasting Menu*).
- **6-Pic Dinner Recap:** Wide top hero + 2×2 middle plates + wide bottom banner with `16px` white separation bars.

---

## Mode 2: **3D** Subject-Lift & Pop-Out Effects (Nano Banana `image-generator`)
Use when the user asks for a **3D version**, **hero element pop-out**, or **floating plate/dish** effect:
1. **3D Hero Subject-Lift (`3d_hero`):** Extract the **main subject/element** of the photo (e.g., open caviar tin, plated scallop crudo, cocktail glass) and float it in dynamic 3D tilt over a softly blurred moody or sunlit studio backdrop with deep realistic elevation shadow, preserving exact food textures and zero invented text.
2. **3D Floating Ceramic Plate (`3d_plate` — Saved Favorite):** Entire uncropped plate suspended in subtle 3D perspective above warm alabaster paper (`#F4F0EA`) with soft directional gallery sunlight, deep diffused elevation shadow, and calm bottom space for optional labels.
3. **3D Out-of-Bounds Polaroid Pop-Out (`3d_polaroid`):** Tilted white Polaroid frame where the top of the dish/subject lifts cleanly over the inner frame edge with natural shadow.
4. **3D Tabletop Grazing Angle (`3d_tabletop_low` — Saved Favorite, Never 2D Stretch!):** Re-photograph the exact scene from a physical low tabletop camera angle (`~10°–20°` grazing across the front board/table edge) using `image-generator` (Nano Banana) — **NEVER** fake with ImageMagick `-distort Perspective`. Reveals real side geometry (cylindrical tin/glass walls, board thickness, sculpted dish height, natural parallax, and warm background bokeh) while preserving every original dish/prop.
4. *(Optional)* Layer crisp `--restaurant` / `--date` / `--dish` text afterward using `food_poster.py` or ImageMagick.
