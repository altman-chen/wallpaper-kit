#!/usr/bin/env python3
"""Generate synthetic sample artwork so you can try wallpaper-kit.

Creates four portrait gradient "illustrations" (sky, sun, hills) with
Pillow only — no binary assets needed. Then package them with:

    python examples/make_sample_images.py
    wallpaper-kit examples/sample-images --name sample-set --title "Sample Set"
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw

PALETTES = [
    # (sky top, sky bottom, sun, hill back, hill front)
    ((168, 205, 230), (246, 241, 231), (250, 205, 120), (143, 168, 143), (96, 128, 102)),
    ((240, 200, 190), (252, 240, 225), (245, 150, 120), (190, 160, 150), (140, 110, 105)),
    ((150, 170, 215), (230, 235, 245), (250, 230, 170), (120, 140, 170), (85, 105, 140)),
    ((190, 220, 200), (248, 246, 230), (255, 215, 140), (150, 185, 150), (105, 150, 110)),
]


def _lerp(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def make_image(index: int, width: int = 900, height: int = 1600) -> Image.Image:
    sky_top, sky_bottom, sun, hill_back, hill_front = PALETTES[index % len(PALETTES)]
    im = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(im)
    for y in range(height):
        draw.line([(0, y), (width, y)], fill=_lerp(sky_top, sky_bottom, y / height))
    # Sun, upper right.
    r = width // 6
    cx, cy = int(width * 0.72), int(height * 0.22)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=sun)
    # Two sine hills; the subject mass sits in the lower half, which is
    # exactly what wallpaper-kit's focus_y crop is tuned for.
    for base, amp, phase, colour in (
        (0.68, 0.05, index * 1.3, hill_back),
        (0.82, 0.04, index * 2.1 + 1.0, hill_front),
    ):
        points = [(0, height)]
        for x in range(0, width + 1, 10):
            y = height * (base + amp * math.sin(x / width * math.pi * 2 + phase))
            points.append((x, y))
        points.append((width, height))
        draw.polygon(points, fill=colour)
    return im


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "-o",
        "--output",
        default=str(Path(__file__).parent / "sample-images"),
        help="directory to write sample images into",
    )
    parser.add_argument("--count", type=int, default=4, help="how many images")
    args = parser.parse_args()

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    for i in range(args.count):
        path = out / f"sample_{i + 1:02d}.png"
        make_image(i).save(path)
        print(f"wrote {path}")
    print(f"\nNow try: wallpaper-kit {out} --name sample-set --title 'Sample Set'")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
