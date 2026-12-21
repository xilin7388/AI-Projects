#!/usr/bin/env python3
"""
xi-story-parallax: Convert a single photo into a 1080x1920 (9:16) 60fps
Instagram Stories MP4 with True 3D Depth Parallax (Depth Anything V2)
or fast 2D Ken Burns motion.
"""

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TARGET_W = 1080
TARGET_H = 1920
DEFAULT_MODEL = "depth-anything/Depth-Anything-V2-Small-hf"

INTENSITY_PROFILES = {
    "subtle":   {"fg_zoom": 0.09, "bg_zoom": 0.02, "sway_fg": 22.0, "sway_bg": 5.0,  "y_drift": 8.0},
    "medium":   {"fg_zoom": 0.14, "bg_zoom": 0.03, "sway_fg": 36.0, "sway_bg": 8.0,  "y_drift": 14.0},
    "dramatic": {"fg_zoom": 0.21, "bg_zoom": 0.04, "sway_fg": 52.0, "sway_bg": 11.0, "y_drift": 20.0},
}


def cmd_doctor(_args: argparse.Namespace) -> int:
    info = {
        "python": sys.executable,
        "ffmpeg": shutil.which("ffmpeg"),
        "sips": shutil.which("sips"),
        "packages": {},
        "mps_available": False,
        "cuda_available": False,
    }
    for pkg in ("torch", "transformers", "cv2", "PIL", "numpy"):
        try:
            mod = __import__(pkg)
            info["packages"][pkg] = getattr(mod, "__version__", "ok")
        except ImportError:
            info["packages"][pkg] = None
    try:
        import torch
        info["mps_available"] = bool(torch.backends.mps.is_available())
        info["cuda_available"] = bool(torch.cuda.is_available())
    except Exception:
        pass
    info["ready_3d"] = bool(info["ffmpeg"] and all(info["packages"].values()))
    info["ready_kenburns"] = bool(info["ffmpeg"] and info["packages"].get("cv2") and info["packages"].get("PIL") and info["packages"].get("numpy"))
    print(json.dumps(info, indent=2))
    return 0 if info["ready_3d"] else 1


def load_rgb_image(input_path: Path):
    from PIL import Image, ImageOps
    import numpy as np

    src = input_path
    tmp_png = None
    if src.suffix.lower() in (".heic", ".heif"):
        if not shutil.which("sips"):
            raise RuntimeError("HEIC input requires macOS `sips` or pillow-heif.")
        fd, tmp_name = tempfile.mkstemp(suffix=".png")
        os.close(fd)
        tmp_png = Path(tmp_name)
        subprocess.run(
            ["sips", "-s", "format", "png", str(src), "--out", str(tmp_png)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        src = tmp_png

    try:
        img = Image.open(src)
        img = ImageOps.exif_transpose(img).convert("RGB")
        return np.array(img, dtype=np.uint8)
    finally:
        if tmp_png and tmp_png.exists():
            tmp_png.unlink()


def prepare_canvas(rgb, out_w: int, out_h: int, fit: str, overscan: float = 1.18):
    """Prepare overscanned 9:16 RGB canvas so camera motion never shows black borders."""
    import cv2
    import numpy as np

    cw = int(round(out_w * overscan))
    ch = int(round(out_h * overscan))
    # Ensure even dimensions
    cw += cw % 2
    ch += ch % 2

    h, w = rgb.shape[:2]
    target_ar = cw / ch
    src_ar = w / h

    if fit == "fill":
        if src_ar > target_ar:
            new_h = ch
            new_w = int(round(w * (ch / h)))
        else:
            new_w = cw
            new_h = int(round(h * (cw / w)))
        resized = cv2.resize(rgb, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
        x0 = max(0, (new_w - cw) // 2)
        y0 = max(0, (new_h - ch) // 2)
        return resized[y0 : y0 + ch, x0 : x0 + cw]

    # fit == "blur": place full image centered over matching blurred 9:16 canvas
    # Background fill
    if src_ar > target_ar:
        bg_h, bg_w = ch, int(round(w * (ch / h)))
    else:
        bg_w, bg_h = cw, int(round(h * (cw / w)))
    bg = cv2.resize(rgb, (bg_w, bg_h), interpolation=cv2.INTER_AREA)
    bx0, by0 = (bg_w - cw) // 2, (bg_h - ch) // 2
    bg = bg[by0 : by0 + ch, bx0 : bx0 + cw]
    bg = cv2.GaussianBlur(bg, (0, 0), sigmaX=42, sigmaY=42)
    bg = (bg.astype(np.float32) * 0.72).astype(np.uint8)

    # Foreground fit within safe visible area
    safe_w = int(round(out_w * 0.96))
    safe_h = int(round(out_h * 0.92))
    scale = min(safe_w / w, safe_h / h)
    fg_w, fg_h = int(round(w * scale)), int(round(h * scale))
    fg = cv2.resize(rgb, (fg_w, fg_h), interpolation=cv2.INTER_LANCZOS4)

    ox = (cw - fg_w) // 2
    oy = (ch - fg_h) // 2
    bg[oy : oy + fg_h, ox : ox + fg_w] = fg
    return bg


def estimate_depth(rgb, model_id: str):
    """Run Depth Anything V2 locally (MPS/CUDA/CPU) and return normalized depth [0=far, 1=near]."""
    import cv2
    import numpy as np
    import torch
    from PIL import Image
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation

    if torch.backends.mps.is_available():
        device = torch.device("mps")
    elif torch.cuda.is_available():
        device = torch.device("cuda")
    else:
        device = torch.device("cpu")

    processor = AutoImageProcessor.from_pretrained(model_id)
    model = AutoModelForDepthEstimation.from_pretrained(model_id).to(device)
    model.eval()

    pil_img = Image.fromarray(rgb)
    inputs = processor(images=pil_img, return_tensors="pt").to(device)
    with torch.no_grad():
        outputs = model(**inputs)
        predicted = outputs.predicted_depth

    h, w = rgb.shape[:2]
    depth = torch.nn.functional.interpolate(
        predicted.unsqueeze(1),
        size=(h, w),
        mode="bicubic",
        align_corners=False,
    ).squeeze().cpu().numpy().astype(np.float32)

    # Robust percentile normalization (2nd to 98th percentile) so outliers don't crush range
    lo, hi = np.percentile(depth, 2), np.percentile(depth, 98)
    depth = np.clip((depth - lo) / max(hi - lo, 1e-6), 0.0, 1.0)
    # Light edge-preserving smoothing to reduce micro-noise
    depth = cv2.bilateralFilter(depth, d=9, sigmaColor=0.08, sigmaSpace=12)
    return depth


def build_depth_layers(canvas_rgb, depth_norm):
    """
    Build 4 depth-ordered RGBA strata (Far BG -> Mid-Back -> Mid-Front -> Foreground)
    with Telea background disocclusion inpainting behind closer layers to prevent
    rubber-band edge smearing during 3D parallax motion.
    """
    import cv2
    import numpy as np

    h, w = canvas_rgb.shape[:2]
    # Use quantile-aware cutoffs blended with uniform cuts so every photo gets clean separation
    q25, q55, q80 = np.quantile(depth_norm, [0.28, 0.58, 0.80])
    cuts = [
        float(0.5 * 0.25 + 0.5 * q25),
        float(0.5 * 0.55 + 0.5 * q55),
        float(0.5 * 0.78 + 0.5 * q80),
    ]

    # Soft alpha masks for layers 1, 2, 3 (layer 0 is full opaque background)
    # Feather width keeps transitions organic & avoids hard cutout halos
    feather = 0.065
    def soft_step(val, thresh):
        m = np.clip((val - (thresh - feather)) / (2.0 * feather), 0.0, 1.0)
        return (m * m * (3.0 - 2.0 * m)).astype(np.float32)

    masks_ge = [soft_step(depth_norm, c) for c in cuts]

    # Build inpainted RGB plates for lower layers so shifting upper layers never exposes gaps
    bgr = cv2.cvtColor(canvas_rgb, cv2.COLOR_RGB2BGR)
    # Downscale for fast, clean Telea inpainting, then blend inpainted region back at full res
    scale_imp = 0.5
    small_w, small_h = int(w * scale_imp), int(h * scale_imp)
    bgr_small = cv2.resize(bgr, (small_w, small_h), interpolation=cv2.INTER_AREA)

    def inpaint_occluded(mask_above):
        hard = (mask_above > 0.35).astype(np.uint8) * 255
        hard_s = cv2.resize(hard, (small_w, small_h), interpolation=cv2.INTER_NEAREST)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))
        dilated_s = cv2.dilate(hard_s, kernel, iterations=1)
        inpainted_s = cv2.inpaint(bgr_small, dilated_s, inpaintRadius=7, flags=cv2.INPAINT_TELEA)
        inpainted = cv2.resize(inpainted_s, (w, h), interpolation=cv2.INTER_CUBIC)
        inpainted_rgb = cv2.cvtColor(inpainted, cv2.COLOR_BGR2RGB)
        # Only replace occluded pixels (keep original crisp pixels everywhere else)
        blend = cv2.GaussianBlur(
            cv2.resize(dilated_s, (w, h), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255.0,
            (0, 0),
            sigmaX=5,
        )[..., None]
        out = canvas_rgb.astype(np.float32) * (1.0 - blend) + inpainted_rgb.astype(np.float32) * blend
        return out.astype(np.uint8)

    layer0_rgb = inpaint_occluded(masks_ge[0])  # Far background
    layer1_rgb = inpaint_occluded(masks_ge[1])  # Mid-back
    layer2_rgb = inpaint_occluded(masks_ge[2])  # Mid-front
    layer3_rgb = canvas_rgb                     # Foreground (never occluded)

    # Layer alphas & relative depth parallax weights [0.0=far, 1.0=near]
    layers = [
        {"rgb": layer0_rgb, "alpha": None,       "weight": 0.10},
        {"rgb": layer1_rgb, "alpha": masks_ge[0], "weight": 0.38},
        {"rgb": layer2_rgb, "alpha": masks_ge[1], "weight": 0.68},
        {"rgb": layer3_rgb, "alpha": masks_ge[2], "weight": 1.00},
    ]
    return layers


def ease_in_out(t: float) -> float:
    return 0.5 - 0.5 * math.cos(math.pi * t)


def camera_params(progress: float, motion: str, profile: dict):
    """Return (zoom_progress, dx_factor, dy_factor) for normalized frame progress in [0, 1]."""
    e = ease_in_out(progress)
    if motion == "zoom-in":
        return e, 0.0, -e * 0.45
    elif motion == "zoom-out":
        inv = 1.0 - e
        return inv, 0.0, -inv * 0.45
    elif motion == "breathe":
        # Smooth push in (0 -> 0.5) then pull out (0.5 -> 1.0)
        b = 0.5 - 0.5 * math.cos(2.0 * math.pi * progress)
        return b, math.sin(2.0 * math.pi * progress) * 0.20, -b * 0.35
    elif motion == "sway":
        # Gentle 3D horizontal arc + subtle push-in
        sx = math.sin(2.0 * math.pi * progress)
        sy = (1.0 - math.cos(2.0 * math.pi * progress)) * 0.35
        return 0.35 + 0.35 * e, sx, -sy
    return e, 0.0, 0.0


def warp_layer(img, scale: float, tx: float, ty: float, out_w: int, out_h: int):
    import cv2
    import numpy as np

    ch, cw = img.shape[:2]
    cx, cy = cw / 2.0, ch / 2.0
    ox, oy = out_w / 2.0, out_h / 2.0
    M = np.array(
        [
            [scale, 0.0, ox - cx * scale + tx],
            [0.0, scale, oy - cy * scale + ty],
        ],
        dtype=np.float32,
    )
    return cv2.warpAffine(
        img,
        M,
        (out_w, out_h),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REFLECT_101,
    )


def start_ffmpeg(output_path: Path, width: int, height: int, fps: int):
    cmd = [
        "ffmpeg",
        "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{width}x{height}",
        "-r", str(fps),
        "-i", "-",
        "-an",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "17",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(output_path),
    ]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def cmd_render(args: argparse.Namespace) -> int:
    import cv2
    import numpy as np
    from PIL import Image

    in_path = Path(args.input).expanduser().resolve()
    if not in_path.exists():
        print(f"Error: input file not found: {in_path}", file=sys.stderr)
        return 2

    out_path = (
        Path(args.output).expanduser().resolve()
        if args.output
        else in_path.with_name(f"{in_path.stem}_story_{args.engine}_{args.motion}.mp4")
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)

    profile = INTENSITY_PROFILES[args.intensity]
    total_frames = max(2, int(round(args.duration * args.fps)))

    rgb = load_rgb_image(in_path)
    canvas = prepare_canvas(rgb, TARGET_W, TARGET_H, fit=args.fit, overscan=1.20)

    layers = None
    if args.engine == "3d":
        depth = estimate_depth(canvas, args.depth_model)
        if args.save_depth:
            depth_png = out_path.with_name(f"{out_path.stem}_depth.png")
            Image.fromarray((depth * 255).astype(np.uint8)).save(depth_png)
        layers = build_depth_layers(canvas, depth)

    proc = start_ffmpeg(out_path, TARGET_W, TARGET_H, args.fps)
    assert proc.stdin is not None

    rc = 0
    stderr = ""
    try:
        for i in range(total_frames):
            p = i / (total_frames - 1)
            z_prog, dx_f, dy_f = camera_params(p, args.motion, profile)

            if args.engine == "kenburns":
                scale = 1.0 + z_prog * profile["fg_zoom"] * 0.85
                tx = dx_f * profile["sway_fg"] * 0.6
                ty = dy_f * profile["y_drift"]
                frame = warp_layer(canvas, scale, tx, ty, TARGET_W, TARGET_H)
            else:
                # Back-to-front 2.5D parallax compositing
                comp = None
                for lyr in layers:
                    wgt = lyr["weight"]
                    zoom_amt = profile["bg_zoom"] + wgt * (profile["fg_zoom"] - profile["bg_zoom"])
                    sway_amt = profile["sway_bg"] + wgt * (profile["sway_fg"] - profile["sway_bg"])
                    scale = 1.0 + z_prog * zoom_amt
                    tx = dx_f * sway_amt
                    ty = dy_f * profile["y_drift"] * (0.25 + 0.75 * wgt)

                    w_rgb = warp_layer(lyr["rgb"], scale, tx, ty, TARGET_W, TARGET_H).astype(np.float32)
                    if lyr["alpha"] is None:
                        comp = w_rgb
                    else:
                        w_a = warp_layer(lyr["alpha"], scale, tx, ty, TARGET_W, TARGET_H)[..., None]
                        comp = comp * (1.0 - w_a) + w_rgb * w_a
                frame = np.clip(comp, 0, 255).astype(np.uint8)

            proc.stdin.write(frame.tobytes())
    finally:
        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
        rc = proc.wait()

    if rc != 0:
        print(f"ffmpeg failed (rc={rc}):\n{stderr}", file=sys.stderr)
        return rc

    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(
        json.dumps(
            {
                "status": "ok",
                "output": str(out_path),
                "engine": args.engine,
                "motion": args.motion,
                "intensity": args.intensity,
                "fit": args.fit,
                "resolution": f"{TARGET_W}x{TARGET_H}",
                "fps": args.fps,
                "duration_sec": args.duration,
                "size_mb": round(size_mb, 2),
            },
            indent=2,
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Create 9:16 60fps IG Story parallax videos from a single photo.")
    sub = p.add_subparsers(dest="command", required=True)

    d = sub.add_parser("doctor", help="Check ffmpeg, Python packages, and GPU availability")
    d.set_defaults(func=cmd_doctor)

    r = sub.add_parser("render", help="Render an IG Story MP4 from a single photo")
    r.add_argument("--input", required=True, help="Path to source image (JPG, PNG, HEIC)")
    r.add_argument("--output", help="Output MP4 path (optional)")
    r.add_argument("--engine", choices=("3d", "kenburns"), default="3d")
    r.add_argument("--motion", choices=("zoom-in", "zoom-out", "breathe", "sway"), default="zoom-in")
    r.add_argument("--duration", type=float, default=5.0)
    r.add_argument("--fps", type=int, default=60)
    r.add_argument("--intensity", choices=("subtle", "medium", "dramatic"), default="medium")
    r.add_argument("--fit", choices=("fill", "blur"), default="fill")
    r.add_argument("--depth-model", default=DEFAULT_MODEL)
    r.add_argument("--save-depth", action="store_true")
    r.set_defaults(func=cmd_render)
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
