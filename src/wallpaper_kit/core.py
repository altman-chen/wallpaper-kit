"""Core image transforms and set packaging for wallpaper-kit.

The transforms here turn a handful of portrait source images into a
ready-to-share wallpaper set: phone, iPad and desktop variants, a
transparent sticker sheet, preview images, a usage note and a zip archive.
"""

from __future__ import annotations

import math
import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Sequence, Tuple, Union

from PIL import Image, ImageDraw, ImageFilter, ImageFont

__all__ = [
    "CREAM",
    "INK",
    "SAGE",
    "PHONE_SIZES",
    "IPAD_SIZE",
    "DESKTOP_SIZES",
    "STICKER_SHEET_SIZE",
    "PREVIEW_SIZE",
    "SUPPORTED_EXTENSIONS",
    "PackageResult",
    "cover_crop",
    "rounded",
    "phone_variant",
    "ipad_variant",
    "desktop_variant",
    "sticker_sheet",
    "preview_cover",
    "preview_flat",
    "load_font",
    "find_source_images",
    "package_set",
]

Color = Tuple[int, int, int]
Size = Tuple[int, int]
PathLike = Union[str, Path]

#: Default palette (warm cream background, soft ink text, sage accent).
CREAM: Color = (246, 241, 231)
INK: Color = (74, 66, 58)
SAGE: Color = (143, 168, 143)

#: Output sizes used by :func:`package_set`.
PHONE_SIZES: Tuple[Size, ...] = ((1290, 2796), (1080, 2400))
IPAD_SIZE: Size = (2048, 2732)
DESKTOP_SIZES: Tuple[Size, ...] = ((3840, 2160), (2560, 1440))
STICKER_SHEET_SIZE: Size = (2048, 2732)
PREVIEW_SIZE: Size = (1242, 1660)
PREVIEW_FLAT_SIZE: Size = (1600, 1000)

SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def _clamp01(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def cover_crop(
    im: Image.Image,
    target_width: int,
    target_height: int,
    focus_y: float = 0.72,
    focus_x: float = 0.5,
) -> Image.Image:
    """Resize and crop ``im`` so it exactly fills the target size.

    The image is scaled until it covers the target box (like CSS
    ``background-size: cover``), then cropped. ``focus_y`` controls where
    the vertical crop window sits: ``0.0`` keeps the top of the image,
    ``1.0`` keeps the bottom. The default of ``0.72`` suits portrait
    artwork whose subject sits in the lower half. ``focus_x`` does the
    same horizontally. Values outside ``[0, 1]`` are clamped.
    """
    if target_width <= 0 or target_height <= 0:
        raise ValueError("target size must be positive")
    sw, sh = im.size
    scale = max(target_width / sw, target_height / sh)
    nw = max(target_width, round(sw * scale))
    nh = max(target_height, round(sh * scale))
    resized = im.resize((nw, nh), Image.LANCZOS)
    x = int((nw - target_width) * _clamp01(focus_x))
    y = int((nh - target_height) * _clamp01(focus_y))
    x = max(0, min(x, nw - target_width))
    y = max(0, min(y, nh - target_height))
    return resized.crop((x, y, x + target_width, y + target_height))


def rounded(im: Image.Image, radius: int) -> Image.Image:
    """Return a copy of ``im`` (RGBA) with rounded, transparent corners."""
    mask = Image.new("L", im.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([0, 0, im.width, im.height], radius, fill=255)
    out = im.convert("RGBA")
    out.putalpha(mask)
    return out


def phone_variant(
    im: Image.Image, size: Size = PHONE_SIZES[0], focus_y: float = 0.72
) -> Image.Image:
    """Full-bleed phone wallpaper at ``size``."""
    return cover_crop(im, size[0], size[1], focus_y=focus_y)


def ipad_variant(
    im: Image.Image, size: Size = IPAD_SIZE, focus_y: float = 0.85
) -> Image.Image:
    """iPad wallpaper (3:4); the crop favours the lower scene by default."""
    return cover_crop(im, size[0], size[1], focus_y=focus_y)


def desktop_variant(
    im: Image.Image,
    size: Size = DESKTOP_SIZES[0],
    focus_y: float = 0.97,
    background: Color = CREAM,
) -> Image.Image:
    """Desktop wallpaper: blurred ambience plus a card on the right.

    The left side stays calm so desktop icons remain readable. The blur
    backdrop is computed at reduced resolution and upscaled, which looks
    the same but is much faster at 4K.
    """
    tw, th = size
    small_w, small_h = max(1, tw // 8), max(1, th // 8)
    blur = (
        cover_crop(im, small_w, small_h, focus_y=focus_y)
        .filter(ImageFilter.GaussianBlur(12))
        .resize((tw, th), Image.BILINEAR)
    )
    bg = Image.blend(Image.new("RGB", (tw, th), background), blur, 0.35)
    card_h = int(th * 0.80)
    card_w = int(card_h * 0.72)
    radius = max(8, int(48 * th / 2160))
    card = rounded(cover_crop(im, card_w, card_h, focus_y=focus_y), radius)
    bg.paste(
        card,
        (tw - card_w - int(tw * 0.06), th - card_h - int(th * 0.07)),
        card,
    )
    return bg


def sticker_sheet(
    imgs: Sequence[Image.Image],
    size: Size = STICKER_SHEET_SIZE,
    focus_y: float = 0.9,
) -> Image.Image:
    """Transparent PNG sheet of rounded cards, for journaling apps.

    Cards are laid out in a two-column grid. The sheet keeps a
    transparent background so it can be imported into note-taking apps
    (GoodNotes, Notability, ...) as stickers.
    """
    if not imgs:
        raise ValueError("sticker_sheet needs at least one image")
    tw, th = size
    sheet = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    cols = 2 if len(imgs) > 1 else 1
    rows = math.ceil(len(imgs) / cols)
    margin_x = int(tw * 0.045)
    top = int(th * 0.095)
    gap_x = int(tw * 0.05)
    gap_y = int(th * 0.065)
    card_w = (tw - 2 * margin_x - (cols - 1) * gap_x) // cols
    card_h = (th - top - int(th * 0.03) - (rows - 1) * gap_y) // rows
    radius = max(8, int(60 * tw / 2048))
    for i, im in enumerate(imgs):
        x = margin_x + (i % cols) * (card_w + gap_x)
        y = top + (i // cols) * (card_h + gap_y)
        card = rounded(cover_crop(im, card_w, card_h, focus_y=focus_y), radius)
        sheet.paste(card, (x, y), card)
    return sheet


def load_font(
    font_path: Optional[PathLike], size: int
) -> ImageFont.ImageFont:
    """Load a TrueType font, falling back to Pillow's default font.

    ``font_path`` may be ``None`` or point to a missing/unreadable file;
    in both cases Pillow's bundled default font is used instead of
    raising, so previews always render.
    """
    if font_path:
        try:
            return ImageFont.truetype(str(font_path), size)
        except (OSError, IOError):
            pass
    try:
        return ImageFont.load_default(size=size)  # Pillow >= 9.2
    except TypeError:  # pragma: no cover - very old Pillow
        return ImageFont.load_default()


def preview_cover(
    imgs: Sequence[Image.Image],
    title: str,
    subtitle: str = "",
    size: Size = PREVIEW_SIZE,
    font: Optional[PathLike] = None,
    font_bold: Optional[PathLike] = None,
    background: Color = CREAM,
) -> Image.Image:
    """3:4 preview cover: title, subtitle and a grid of up to 4 cards."""
    if not imgs:
        raise ValueError("preview_cover needs at least one image")
    tw, th = size
    bg = Image.new("RGB", (tw, th), background)
    draw = ImageDraw.Draw(bg)
    scale = tw / 1242
    f_title = load_font(font_bold or font, max(12, int(76 * scale)))
    f_sub = load_font(font, max(10, int(40 * scale)))
    draw.text((tw // 2, int(92 * scale)), title, font=f_title, fill=INK, anchor="mm")
    if subtitle:
        draw.text(
            (tw // 2, int(172 * scale)), subtitle, font=f_sub, fill=SAGE, anchor="mm"
        )
    cols = 2 if len(imgs) > 1 else 1
    shown = list(imgs[:4])
    rows = math.ceil(len(shown) / cols)
    margin = int(48 * scale)
    gap = int(36 * scale)
    top = int(250 * scale)
    card_w = (tw - 2 * margin - (cols - 1) * gap) // cols
    card_h = (th - top - margin - (rows - 1) * gap) // rows
    radius = max(6, int(36 * scale))
    for i, im in enumerate(shown):
        x = margin + (i % cols) * (card_w + gap)
        y = top + (i // cols) * (card_h + gap)
        card = rounded(cover_crop(im, card_w, card_h, focus_y=0.96), radius)
        bg.paste(card, (x, y), card)
    return bg


def preview_flat(
    imgs: Sequence[Image.Image],
    size: Size = PREVIEW_FLAT_SIZE,
    background: Color = CREAM,
) -> Image.Image:
    """Landscape preview with the phone variants laid out side by side."""
    if not imgs:
        raise ValueError("preview_flat needs at least one image")
    tw, th = size
    shown = list(imgs[:4])
    bg = Image.new("RGB", (tw, th), background)
    margin = int(tw * 0.025)
    gap = int(tw * 0.012)
    card_w = (tw - 2 * margin - (len(shown) - 1) * gap) // len(shown)
    card_h = int(th * 0.78)
    y = (th - card_h) // 2
    radius = max(6, int(28 * tw / 1600))
    for i, im in enumerate(shown):
        card = rounded(cover_crop(im, card_w, card_h), radius)
        bg.paste(card, (margin + i * (card_w + gap), y), card)
    return bg


def find_source_images(source_dir: PathLike) -> list[Path]:
    """List supported source images in ``source_dir``, sorted by name.

    If the directory itself holds no images but contains a ``source/``
    subdirectory with images, that subdirectory is used instead (the
    layout this tool originally grew out of).
    """
    root = Path(source_dir)
    if not root.is_dir():
        raise NotADirectoryError(f"source directory does not exist: {root}")

    def collect(directory: Path) -> list[Path]:
        return sorted(
            p
            for p in directory.iterdir()
            if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
        )

    images = collect(root)
    if not images and (root / "source").is_dir():
        images = collect(root / "source")
    return images


def _sanitize_name(name: str) -> str:
    cleaned = re.sub(r"[^\w.-]+", "-", name.strip(), flags=re.UNICODE).strip("-.")
    return cleaned or "wallpaper-set"


@dataclass
class PackageResult:
    """Paths produced by :func:`package_set`."""

    output_dir: Path
    files: list[Path] = field(default_factory=list)
    zip_path: Optional[Path] = None
    source_count: int = 0


def _usage_note(name: str, count: int) -> str:
    return (
        f"{name}\n"
        "\n"
        f"This set contains {count} artwork(s) in three formats:\n"
        "- phone/    phone wallpapers (1290x2796 and 1080x2400)\n"
        "- ipad/     iPad wallpapers (2048x2732) plus a transparent\n"
        "            sticker sheet (PNG) for journaling apps\n"
        "- desktop/  desktop wallpapers (3840x2160 and 2560x1440)\n"
        "- preview/  preview images of the whole set\n"
        "\n"
        "To use: save the images to your photo library and set them as\n"
        "wallpaper, or pick them from your system wallpaper settings.\n"
        "The sticker sheet can be imported into apps such as GoodNotes\n"
        "or Notability.\n"
        "\n"
        f"{name}\n"
        "\n"
        f"本套图包含 {count} 张作品的三种规格：手机壁纸（1290x2796 / "
        "1080x2400）、iPad 壁纸（2048x2732）与透明底手帐贴纸页、"
        "电脑桌面（3840x2160 / 2560x1440），另附预览图。\n"
        "导入方式：保存到相册后设为壁纸，或在系统设置中更换桌面背景；"
        "贴纸页可导入 GoodNotes / Notability 等手帐应用。\n"
    )


def package_set(
    source_dir: PathLike,
    output_dir: PathLike,
    name: Optional[str] = None,
    title: Optional[str] = None,
    subtitle: str = "Phone + iPad + Desktop wallpaper set",
    focus_y: float = 0.72,
    font: Optional[PathLike] = None,
    font_bold: Optional[PathLike] = None,
    quality: int = 92,
    make_zip: bool = True,
) -> PackageResult:
    """Build a complete wallpaper set from a directory of source images.

    ``source_dir`` holds the portrait source images (png/jpg/jpeg/webp).
    The set is written to ``output_dir/<name>/`` with ``phone/``,
    ``ipad/``, ``desktop/`` and ``preview/`` subdirectories plus a
    ``README.txt`` usage note, and optionally zipped to
    ``output_dir/<name>.zip``.
    """
    sources = find_source_images(source_dir)
    if not sources:
        raise ValueError(
            f"no source images ({', '.join(sorted(SUPPORTED_EXTENSIONS))}) "
            f"found in {source_dir}"
        )
    set_name = _sanitize_name(name or Path(source_dir).resolve().name)
    display_title = title or set_name
    out_root = Path(output_dir)
    out = out_root / set_name
    dirs = {key: out / key for key in ("phone", "ipad", "desktop", "preview")}
    for directory in dirs.values():
        directory.mkdir(parents=True, exist_ok=True)

    imgs: list[Image.Image] = []
    for path in sources:
        with Image.open(path) as opened:
            imgs.append(opened.convert("RGB"))

    result = PackageResult(output_dir=out, source_count=len(imgs))

    def save(im: Image.Image, path: Path) -> None:
        if path.suffix.lower() in {".jpg", ".jpeg"}:
            im.convert("RGB").save(path, quality=quality)
        else:
            im.save(path)
        result.files.append(path)

    for i, im in enumerate(imgs, 1):
        for size in PHONE_SIZES:
            save(
                phone_variant(im, size, focus_y=focus_y),
                dirs["phone"] / f"phone_{i:02d}_{size[0]}x{size[1]}.jpg",
            )
        save(
            ipad_variant(im),
            dirs["ipad"] / f"ipad_{i:02d}_{IPAD_SIZE[0]}x{IPAD_SIZE[1]}.jpg",
        )
        for size in DESKTOP_SIZES:
            save(
                desktop_variant(im, size),
                dirs["desktop"] / f"desktop_{i:02d}_{size[0]}x{size[1]}.jpg",
            )

    save(
        sticker_sheet(imgs),
        dirs["ipad"]
        / f"sticker-sheet_{STICKER_SHEET_SIZE[0]}x{STICKER_SHEET_SIZE[1]}.png",
    )
    save(
        preview_cover(
            imgs, display_title, subtitle, font=font, font_bold=font_bold
        ),
        dirs["preview"] / f"preview_{PREVIEW_SIZE[0]}x{PREVIEW_SIZE[1]}.jpg",
    )
    save(
        preview_flat(imgs),
        dirs["preview"]
        / f"preview-flat_{PREVIEW_FLAT_SIZE[0]}x{PREVIEW_FLAT_SIZE[1]}.jpg",
    )

    note_path = out / "README.txt"
    note_path.write_text(_usage_note(display_title, len(imgs)), encoding="utf-8")
    result.files.append(note_path)

    if make_zip:
        zip_path = out_root / f"{set_name}.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(result.files):
                archive.write(path, path.relative_to(out_root))
        result.zip_path = zip_path

    return result
