---
name: xi-food-studio
description: Design and render 1080×1920 (9:16) Instagram Stories food & dining visuals in **2D** (uncropped parameterized posters, 3-card flight, 4-pic & 6-pic full-bleed grids) and **3D** (Reconstructed Zoom Out, Pop-Out Polaroid, Low Angle tabletop reconstruction). Every preset supports easy casual nicknames plus optional --restaurant, --date, --dish, and --rating labels, menu-grounded dish guessing, and strict glyph/frame QA.
---

# Xi Food Studio (`/xi-food-studio`) — 2D & 3D

Single unified skill covering **2D deterministic layouts** and **3D Nano Banana renders** for **1080×1920 (9:16)** Instagram Stories. Say any **nickname** below when asking for an edit!

## Quick Nickname Table

| Nickname (Say This) | Preset Key | Mode | What It Does |
| :--- | :--- | :--- | :--- |
| **"Magazine Line"** | `editorial` | 2D | Uncropped dish over ambient blur, serif header, hairline dish line |
| **"Bottom Card"** | `michelin_card` | 2D | Uncropped dish with floating cream tasting card at bottom |
| **"Cover"** | `magazine_cover` | 2D | Hairline border, centered serif masthead, issue date, dish callout |
| **"Single Polaroid"** | `polaroid_stamp` | 2D | Tilted white Polaroid (uncropped) over blurred macro backdrop |
| **"Zoomed Out"** | `zoomed_out` | 2D | Full dish (~68–76% width) on photo-matched margin (`auto` \| `warm` \| `dark`) |
| **"3-Card Flight"** | `tasting_flight` | 2D | 3 staggered tilted Polaroids on linen (`6a` with title / `6b` no text) |
| **"4-Pic Grid"** | `grid_4` | 2D | Full-bleed 2×2 tasting menu with `18px` white separation bars |
| **"6-Pic Recap"** | `recap_6` | 2D | Wide hero + 2×2 middle plates + wide banner (`16px` white bars) |
| **"Studio Zoom Out"** ★ | `3d_zoom_out` | 3D | Reconstructed wider shot matching photo tones (`auto` \| `warm` \| `dark`) |
| **"Pop-Out Polaroid"** | `3d_polaroid` | 3D | Dishes lift and break past white Polaroid frame edges |
| **"Low Angle"** ★ | `3d_low_angle` | 3D | True `~10°–20°` tabletop camera reconstruction (never 2D stretch) |

## Core Guardrails
- **Preserve Full Frame by Default:** Never silently center-crop `3:4`, `4:3`, or `1:1` photos into `9:16`. Use `--fit contain` (100% original dish/plate visible over a softly blurred ambient backdrop) unless the user explicitly asks for full-bleed `--fit cover`.
- **Crisp Dividers:** For multi-photo full-bleed collages, use **`16–22px` white separation bars** on `1080px` width (avoid faint `4–8px` lines).
- **Menu-Grounded Captions:** When guessing dish names for a known restaurant, run `search_web` for the restaurant's current tasting menu first and match visually against the plating.
- **True 3D Camera Angles (Never 2D Stretch):** For **"Low Angle"** (`3d_low_angle`) or any bottom-up/re-angled view, **NEVER** fake it with ImageMagick `-distort Perspective`. Use `image-generator` (Nano Banana) to genuinely reconstruct 3D side geometry (cylindrical tin/glass walls, board thickness, sculpted dish height, natural parallax, warm bokeh).
- **Glyph & Mobile QA Gate:** Always inspect rendered images via `read_file` to verify zero dropped Unicode glyphs (prefer clean ASCII like `3 MICHELIN STARS` instead of `★` in `Courier New`). Present multiple images stacked directly inline for mobile (no carousel wrapper).

---

## Mode 1: **2D** Posters & General Collages (ImageMagick, Fast & Exact)

### Single-Pic Posters (`scripts/food_poster.py`)
All text parameters (`--restaurant`, `--date`, `--dish`, `--rating`) are optional — blank fields are cleanly omitted:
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

### Multi-Photo Collages (2–6 Photos)
- **"3-Card Flight" (`tasting_flight`):** General 2D collage (works for any 3 photos). Three staggered tilted white Polaroids over cream linen (`#f3efe9`) with soft directional shadows and optional top-right title/date.
- **"4-Pic Grid" (`grid_4`):** Full-bleed 2×2 with `18px` white bars + optional dark pill badge (*Tasting Menu*).
- **"6-Pic Recap" (`recap_6`):** Wide top hero + 2×2 middle plates + wide bottom banner with `16px` white bars.

---

## Mode 2: **3D** Renders (Nano Banana `image-generator`)
- **"Studio Zoom Out" (`3d_zoom_out` — Favorite):** Reconstruct a wider, zoomed-out photographic shot of what the full dish/plate naturally looks like resting on a surface with natural contact shadow — **extending cropped plate rims/table space cleanly** (not a floating cut-out). Match the **original photo's own color tones & lighting by default (`auto`)**, and offer the user optional mood overrides: **`warm`** (bright warm cream/linen daytime setting) vs. **`dark`** (moody candlelit charcoal/walnut dinner setting).
- **"Pop-Out Polaroid" (`3d_polaroid`):** Tilted white Polaroid frame(s) where the dish lifts cleanly over the inner frame edge with realistic drop shadow over a crisp full-bleed backdrop.
- **"Low Angle" (`3d_low_angle` — Favorite):** Re-photograph the exact scene from a physical low tabletop camera height (`~10°–20°` grazing across the front board/table edge) via Nano Banana with real side walls, board thickness, dish height, and shallow bokeh.
