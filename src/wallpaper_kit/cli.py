"""Command-line interface for wallpaper-kit."""

from __future__ import annotations

import argparse
import sys
from typing import Optional, Sequence

from . import __version__
from .core import package_set


def _focus_y(value: str) -> float:
    try:
        number = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a number: {value!r}")
    if not 0.0 <= number <= 1.0:
        raise argparse.ArgumentTypeError("focus-y must be between 0.0 and 1.0")
    return number


def _quality(value: str) -> int:
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not an integer: {value!r}")
    if not 1 <= number <= 100:
        raise argparse.ArgumentTypeError("quality must be between 1 and 100")
    return number


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wallpaper-kit",
        description=(
            "Package portrait source images into a phone + iPad + desktop "
            "wallpaper set with a sticker sheet, previews and a zip archive."
        ),
    )
    parser.add_argument(
        "source",
        help="directory containing source images (png/jpg/jpeg/webp); "
        "a source/ subdirectory is used if the directory itself is empty",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="dist",
        help="output directory (default: %(default)s)",
    )
    parser.add_argument(
        "--name",
        default=None,
        help="set name used for the output folder and zip "
        "(default: source directory name)",
    )
    parser.add_argument(
        "--title",
        default=None,
        help="title drawn on the preview cover (default: set name)",
    )
    parser.add_argument(
        "--subtitle",
        default="Phone + iPad + Desktop wallpaper set",
        help="subtitle drawn on the preview cover",
    )
    parser.add_argument(
        "--focus-y",
        type=_focus_y,
        default=0.72,
        help="vertical crop focus for phone variants, 0.0 (top) to "
        "1.0 (bottom) (default: %(default)s)",
    )
    parser.add_argument(
        "--font",
        default=None,
        help="path to a TrueType font for the preview subtitle; "
        "falls back to Pillow's default font when omitted or unreadable",
    )
    parser.add_argument(
        "--font-bold",
        default=None,
        help="path to a bold TrueType font for the preview title; "
        "falls back to --font, then to Pillow's default font",
    )
    parser.add_argument(
        "--quality",
        type=_quality,
        default=92,
        help="JPEG quality, 1-100 (default: %(default)s)",
    )
    parser.add_argument(
        "--no-zip",
        action="store_true",
        help="skip creating the zip archive",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = package_set(
            source_dir=args.source,
            output_dir=args.output,
            name=args.name,
            title=args.title,
            subtitle=args.subtitle,
            focus_y=args.focus_y,
            font=args.font,
            font_bold=args.font_bold,
            quality=args.quality,
            make_zip=not args.no_zip,
        )
    except (NotADirectoryError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(
        f"Packaged {result.source_count} source image(s) "
        f"into {result.output_dir} ({len(result.files)} files)"
    )
    if result.zip_path is not None:
        size_mb = result.zip_path.stat().st_size / 1e6
        print(f"Zip archive: {result.zip_path} ({size_mb:.1f} MB)")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
