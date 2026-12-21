---
name: xi-story-parallax
description: >-
  Turns a single photo (JPG, PNG, or iPhone HEIC) into a smooth 1080x1920 (9:16)
  60fps Instagram Stories MP4 video with true 3D depth parallax (Google Photos
  Cinematic Photo look via local Depth Anything V2 on Apple Silicon) or fast 2D
  Ken Burns zoom/pan, then optionally uploads the full-resolution MP4 to Google
  Drive for 1-tap iPhone Camera Roll saving. Use whenever the user asks to
  animate a photo, make a parallax or Ken Burns video, turn a photo into an IG
  Story video, or recreate the Google Photos zoom-in/zoom-out effect.
---

# Story Parallax Video Maker (`/xi-story-parallax`)

Creates silky **1080×1920 (9:16) 60fps H.264 MP4** Instagram Stories videos from a single photo — 100% locally on Apple Silicon with zero API keys or cloud rendering costs.

## Two Motion Engines
1. **`3d` (Default — True 3D Depth Parallax):** Uses **Depth Anything V2 Small** locally on Apple Silicon GPU (`mps`) to estimate scene depth, inpaints occluded background edges behind foreground silhouettes, and composites 4 depth-ordered strata with depth-proportional virtual camera motion (recreating Google Photos' Cinematic Photo effect without edge-smearing).
2. **`kenburns` (Fast 2D Smooth Zoom/Pan):** Subpixel ease-in-out zoom/pan rendered in ~2 seconds — ideal for flat/architectural shots or instant previews.

## Helper Script
Resolve relative to this `SKILL.md`:
- [scripts/story_parallax.py](./scripts/story_parallax.py) — CLI with `doctor` and `render` subcommands.
- Isolated Python venv: `~/.cache/antigravity-toolkit/venvs/story-parallax` (`torch`, `torchvision`, `transformers`, `opencv-python-headless`, `pillow`, `numpy`).

## Step 0: Preflight Check

```bash
~/.cache/antigravity-toolkit/venvs/story-parallax/bin/python \
  <skill-dir>/scripts/story_parallax.py doctor
```

If the venv does not exist yet:
```bash
python3 -m venv ~/.cache/antigravity-toolkit/venvs/story-parallax
~/.cache/antigravity-toolkit/venvs/story-parallax/bin/pip install \
  torch torchvision transformers opencv-python-headless pillow numpy
```

## Step 1: Render an IG Story Video

### Default (3D Parallax · Gentle Zoom-In · 5s · 9:16 @ 60fps)
```bash
~/.cache/antigravity-toolkit/venvs/story-parallax/bin/python \
  <skill-dir>/scripts/story_parallax.py render \
  --input "/path/to/photo.jpg" \
  --output "/path/to/photo_story.mp4"
```

### Presets & Options

| Flag | Values | Default | Notes |
| :--- | :--- | :---: | :--- |
| `--engine` | `3d`, `kenburns` | `3d` | `3d` = Depth Anything V2 layered parallax; `kenburns` = instant 2D zoom |
| `--motion` | `zoom-in`, `zoom-out`, `breathe`, `sway` | `zoom-in` | `breathe` zooms in then smoothly out (seamless loop); `sway` = subtle 3D orbit |
| `--duration` | float seconds (e.g. `5`, `6`, `8`) | `5.0` | Sweet spot for IG Stories (`6.0` recommended for `breathe`) |
| `--intensity` | `subtle`, `medium`, `dramatic` | `medium` | Controls foreground/background separation & zoom depth |
| `--fit` | `fill`, `blur` | `fill` | `fill` = full-bleed 9:16 crop; `blur` = full landscape photo over matching blurred 9:16 backdrop |
| `--fps` | `30`, `60` | `60` | 60fps H.264 `yuv420p` (`+faststart`) for crisp native IG playback |
| `--save-depth` | flag | off | Also saves `<output>_depth.png` for quick visual QA of the depth map |

- **iPhone HEIC photos:** Supported automatically on macOS (converted via built-in `sips` + EXIF auto-rotation).
- **Shared Google Photos album links:** If the user shares a `photos.app.goo.gl/...` link, note that single-photo downloads work best when the user drops the image file directly into chat or saves the photo locally first (Google Photos album pages are client-rendered and often auth/cookie-gated).

## Step 2: Upload to Google Drive for 1-Tap iPhone Saving

Always upload finished IG Story MP4s to Google Drive so the user can save at full 1080×1920 60fps quality on iPhone (avoiding mobile web preview compression):

```bash
gdrive mutate upload "/path/to/photo_story.mp4" \
  --parent "<target-drive-folder-id>" \
  --mime-type video/mp4
```

- Pass `--parent` at runtime using the appropriate Drive folder ID from the user's local rules (never hardcode private Drive folder IDs in this skill).
- Always display both the clickable **Google Drive link** and the **full absolute local file path** alongside its clickable `file://` link.

## Output Checklist
1. Visually inspect a sample frame (or start/mid/end contact strip) on first render to confirm clean framing and zero edge artifacts.
2. Upload the final MP4 to Google Drive via `gdrive mutate upload` and share the direct Drive link.
3. Show the visible absolute local path in backticks alongside the clickable `file://` link.
