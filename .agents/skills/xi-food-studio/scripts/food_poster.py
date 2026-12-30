#!/usr/bin/env python3
"""Parameterized 1080x1920 (9:16) Instagram Stories food poster generator (ImageMagick 7).

Supports 4 distinct design templates:
  - editorial      : Photo with top/bottom gradient scrim, serif title, hairline rule
  - michelin_card  : Photo with sleek floating cream tasting-menu card docked at bottom
  - magazine_cover : Editorial cover with centered masthead, issue date, bottom dish callout
  - polaroid_stamp : 3D tilted white gallery Polaroid over softly blurred macro backdrop

Defaults to --fit contain (100% uncropped original photo over blurred ambient backdrop).
All text parameters (--restaurant, --date, --dish, --rating) are optional.
"""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

W, H = 1080, 1920

FONT_SERIF_ITALIC = "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"
FONT_SERIF_BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
FONT_SANS = "/System/Library/Fonts/Helvetica.ttc"
FONT_MONO = "/System/Library/Fonts/Supplemental/Courier New Bold.ttf"


def _run(cmd: list[str]) -> None:
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}\n{res.stderr.strip()}")


def _fit_bg(src: str, dst: Path, modulate: str = "102,108,100", fit_mode: str = "contain") -> None:
    if fit_mode == "cover":
        _run([
            "magick", src,
            "-resize", f"{W}x{H}^",
            "-gravity", "Center",
            "-extent", f"{W}x{H}",
            "-modulate", modulate,
            "-unsharp", "0x1.0+0.4+0.02",
            str(dst),
        ])
        return
    # Preserve 100% of original photo uncropped over a softly blurred ambient backdrop
    _run([
        "magick", src,
        "(", "+clone", "-resize", f"{W}x{H}^", "-gravity", "Center", "-extent", f"{W}x{H}",
        "-blur", "0x36", "-modulate", "94,104,100", ")",
        "(", "-clone", "0", "-resize", f"{W}x{H}", "-modulate", modulate,
        "-unsharp", "0x1.0+0.4+0.02", ")",
        "-delete", "0", "-gravity", "Center", "-composite",
        str(dst),
    ])


def render_poster(
    src: str,
    dst: Path,
    style: str,
    fit_mode: str = "contain",
    restaurant: str = "",
    date: str = "",
    dish: str = "",
    rating: str = "",
) -> Path:
    dst.parent.mkdir(parents=True, exist_ok=True)
    restaurant = restaurant.strip()
    date = date.strip()
    dish = dish.strip()
    rating = rating.strip()

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        if style == "editorial":
            bg = tmp / "bg.png"
            scrim = tmp / "scrim.png"
            _fit_bg(src, bg, fit_mode=fit_mode)
            _run(["magick", "-size", f"{W}x440", "gradient:rgba(0,0,0,0.70)-rgba(0,0,0,0)", str(scrim)])
            cmd = [
                "magick", str(bg),
                str(scrim), "-gravity", "North", "-composite",
                "(", str(scrim), "-flip", ")", "-gravity", "South", "-composite",
            ]
            if restaurant:
                cmd += [
                    "-stroke", "none", "-fill", "#ffffff",
                    "-font", FONT_SERIF_ITALIC, "-pointsize", "78",
                    "-gravity", "NorthWest", "-annotate", "+64+102", restaurant,
                ]
            sub_top = " · ".join(x for x in [date.upper(), rating] if x)
            if sub_top:
                y_sub = 198 if restaurant else 118
                cmd += [
                    "-stroke", "none", "-fill", "rgba(255,255,255,0.92)",
                    "-font", FONT_MONO, "-pointsize", "22",
                    "-gravity", "NorthWest", "-annotate", f"+68+{y_sub}", sub_top,
                ]
            if dish:
                cmd += [
                    "-stroke", "rgba(255,255,255,0.68)", "-strokewidth", "2", "-fill", "none",
                    "-draw", f"line 64,{H-198} {W-64},{H-198}",
                    "-stroke", "none", "-fill", "#ffffff",
                    "-font", FONT_MONO, "-pointsize", "23",
                    "-gravity", "SouthWest", "-annotate", "+66+136", dish.upper(),
                ]
            cmd += ["-quality", "94", str(dst)]
            _run(cmd)

        elif style == "michelin_card":
            bg = tmp / "bg.png"
            _fit_bg(src, bg, modulate="102,106,100", fit_mode=fit_mode)
            card_w, card_h = 920, 224 if (restaurant or dish or date) else 0
            if card_h == 0:
                _run(["magick", str(bg), "-quality", "94", str(dst)])
                return dst

            card = tmp / "card.png"
            ccmd = [
                "magick", "-size", f"{card_w}x{card_h}", "xc:none",
                "-fill", "rgba(250,248,244,0.94)",
                "-draw", f"roundrectangle 0,0 {card_w-1},{card_h-1} 28,28",
                "-stroke", "rgba(28,25,23,0.12)", "-strokewidth", "2", "-fill", "none",
                "-draw", f"roundrectangle 1,1 {card_w-2},{card_h-2} 28,28",
            ]
            if date or rating:
                meta = "  ·  ".join(x for x in [date.upper(), rating] if x)
                ccmd += [
                    "-stroke", "none", "-fill", "#78716c",
                    "-font", FONT_MONO, "-pointsize", "18",
                    "-gravity", "North", "-annotate", "+0+28", meta,
                ]
            if restaurant:
                ccmd += [
                    "-stroke", "none", "-fill", "#1c1917",
                    "-font", FONT_SERIF_ITALIC, "-pointsize", "52",
                    "-gravity", "Center", "-annotate", "+0+4" if dish else "+0+14", restaurant,
                ]
            if dish:
                ccmd += [
                    "-stroke", "none", "-fill", "#57534e",
                    "-font", FONT_SANS, "-pointsize", "24",
                    "-gravity", "South", "-annotate", "+0+28", dish,
                ]
            ccmd += [
                "(", "+clone", "-background", "rgba(0,0,0,0.28)", "-shadow", "55x16+0+14", ")",
                "+swap", "-background", "none", "-layers", "merge", "+repage",
                str(card),
            ]
            _run(ccmd)
            _run([
                "magick", str(bg),
                str(card), "-gravity", "South", "-geometry", "+0+112", "-composite",
                "-quality", "94", str(dst),
            ])

        elif style == "magazine_cover":
            bg = tmp / "bg.png"
            scrim = tmp / "scrim.png"
            _fit_bg(src, bg, modulate="104,112,100", fit_mode=fit_mode)
            _run(["magick", "-size", f"{W}x420", "gradient:rgba(0,0,0,0.62)-rgba(0,0,0,0)", str(scrim)])
            cmd = [
                "magick", str(bg),
                str(scrim), "-gravity", "North", "-composite",
                "(", str(scrim), "-flip", ")", "-gravity", "South", "-composite",
                "-stroke", "rgba(255,255,255,0.55)", "-strokewidth", "2", "-fill", "none",
                "-draw", f"roundrectangle 38,68 {W-38},{H-68} 0,0",
            ]
            if date:
                cmd += [
                    "-stroke", "none", "-fill", "rgba(255,255,255,0.9)",
                    "-font", FONT_MONO, "-pointsize", "20",
                    "-gravity", "North", "-annotate", "+0+96", date.upper(),
                ]
            if restaurant:
                y_r = 132 if date else 108
                cmd += [
                    "-stroke", "none", "-fill", "#ffffff",
                    "-font", FONT_SERIF_BOLD, "-pointsize", "72",
                    "-gravity", "North", "-annotate", f"+0+{y_r}", restaurant.upper(),
                ]
            if dish:
                cmd += [
                    "-stroke", "none", "-fill", "#ffffff",
                    "-font", FONT_SERIF_ITALIC, "-pointsize", "44",
                    "-gravity", "SouthWest", "-annotate", "+72+142", dish,
                ]
            if rating:
                cmd += [
                    "-stroke", "none", "-fill", "rgba(255,255,255,0.92)",
                    "-font", FONT_MONO, "-pointsize", "22",
                    "-gravity", "SouthEast", "-annotate", "+72+148", rating,
                ]
            cmd += ["-quality", "94", str(dst)]
            _run(cmd)

        elif style == "polaroid_stamp":
            blur_bg = tmp / "blur_bg.png"
            card = tmp / "pol_card.png"
            _run([
                "magick", src,
                "-resize", f"{W}x{H}^", "-gravity", "Center", "-extent", f"{W}x{H}",
                "-blur", "0x28", "-modulate", "76,108,100",
                str(blur_bg),
            ])
            ccmd = [
                "magick", src,
                "-resize", "820x1094" if fit_mode == "contain" else "760x960^",
            ]
            if fit_mode == "cover":
                ccmd += ["-gravity", "Center", "-extent", "760x960"]
            ccmd += [
                "-bordercolor", "#fcfbf7", "-border", "28x28",
                "-background", "#fcfbf7", "-gravity", "South", "-splice", "0x136",
            ]
            if restaurant:
                ccmd += [
                    "-fill", "#1c1917", "-font", FONT_SERIF_ITALIC, "-pointsize", "40",
                    "-gravity", "SouthWest", "-annotate", "+36+64", restaurant,
                ]
            if dish:
                ccmd += [
                    "-fill", "#57534e", "-font", FONT_MONO, "-pointsize", "17",
                    "-gravity", "SouthWest", "-annotate", "+38+30", dish.upper(),
                ]
            if date:
                ccmd += [
                    "-fill", "#78716c", "-font", FONT_MONO, "-pointsize", "17",
                    "-gravity", "SouthEast", "-annotate", "+36+30", date.upper(),
                ]
            ccmd += [
                "-background", "none", "-rotate", "-3.2",
                "(", "+clone", "-background", "rgba(0,0,0,0.52)", "-shadow", "75x22+0+28", ")",
                "+swap", "-background", "none", "-layers", "merge", "+repage",
                str(card),
            ]
            _run(ccmd)
            _run([
                "magick", str(blur_bg),
                str(card), "-gravity", "Center", "-geometry", "+0-14", "-composite",
                "-quality", "94", str(dst),
            ])
        else:
            raise ValueError(f"Unknown style: {style}")

    return dst


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate parameterized 1080x1920 food Story posters.")
    ap.add_argument("--input", required=True, help="Source food photo path")
    ap.add_argument("--output", required=True, help="Output JPEG path")
    ap.add_argument(
        "--style",
        default="editorial",
        choices=["editorial", "michelin_card", "magazine_cover", "polaroid_stamp"],
    )
    ap.add_argument(
        "--fit",
        default="contain",
        choices=["contain", "cover"],
        help="contain preserves 100%% original frame (default); cover fills edge-to-edge",
    )
    ap.add_argument("--restaurant", default="", help="Optional restaurant name or poster title")
    ap.add_argument("--date", default="", help="Optional date label (e.g. 'DEC 26')")
    ap.add_argument("--dish", default="", help="Optional dish name or sub-header")
    ap.add_argument("--rating", default="", help="Optional compact ASCII tag (e.g. '3 MICHELIN STARS')")
    args = ap.parse_args()

    out = render_poster(
        src=args.input,
        dst=Path(args.output),
        style=args.style,
        fit_mode=args.fit,
        restaurant=args.restaurant,
        date=args.date,
        dish=args.dish,
        rating=args.rating,
    )
    print(f"[SAVED] {out} ({out.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
