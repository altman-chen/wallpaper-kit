"""Unit tests for the image transforms in wallpaper_kit.core."""

from __future__ import annotations

import pytest
from PIL import Image

from wallpaper_kit import (
    DESKTOP_SIZES,
    IPAD_SIZE,
    PHONE_SIZES,
    cover_crop,
    desktop_variant,
    ipad_variant,
    phone_variant,
    preview_cover,
    preview_flat,
    rounded,
    sticker_sheet,
)
from wallpaper_kit.core import load_font


def split_image(width: int = 400, height: int = 1200) -> Image.Image:
    """Top half red, bottom half blue — makes crop focus observable."""
    im = Image.new("RGB", (width, height), (255, 0, 0))
    im.paste(Image.new("RGB", (width, height // 2), (0, 0, 255)), (0, height // 2))
    return im


class TestCoverCrop:
    def test_exact_size_from_portrait(self, portrait):
        assert cover_crop(portrait, 300, 650).size == (300, 650)

    def test_exact_size_from_landscape(self):
        landscape = Image.new("RGB", (1600, 900), (10, 20, 30))
        assert cover_crop(landscape, 300, 650).size == (300, 650)

    def test_exact_size_upscaling(self):
        tiny = Image.new("RGB", (50, 80), (10, 20, 30))
        assert cover_crop(tiny, 1290, 2796).size == (1290, 2796)

    def test_focus_y_zero_keeps_top(self):
        out = cover_crop(split_image(), 400, 400, focus_y=0.0)
        # Centre pixel comes from the red top half.
        assert out.getpixel((200, 200))[0] > 200
        assert out.getpixel((200, 200))[2] < 60

    def test_focus_y_one_keeps_bottom(self):
        out = cover_crop(split_image(), 400, 400, focus_y=1.0)
        assert out.getpixel((200, 200))[2] > 200
        assert out.getpixel((200, 200))[0] < 60

    def test_focus_y_out_of_range_is_clamped(self):
        im = split_image()
        assert cover_crop(im, 400, 400, focus_y=-3).tobytes() == cover_crop(
            im, 400, 400, focus_y=0.0
        ).tobytes()
        assert cover_crop(im, 400, 400, focus_y=7).tobytes() == cover_crop(
            im, 400, 400, focus_y=1.0
        ).tobytes()

    def test_rejects_non_positive_target(self, portrait):
        with pytest.raises(ValueError):
            cover_crop(portrait, 0, 100)


class TestRounded:
    def test_corners_transparent_centre_opaque(self, portrait):
        out = rounded(portrait, 60)
        assert out.mode == "RGBA"
        assert out.getpixel((0, 0))[3] == 0
        assert out.getpixel((out.width - 1, 0))[3] == 0
        assert out.getpixel((out.width // 2, out.height // 2))[3] == 255

    def test_size_preserved(self, portrait):
        assert rounded(portrait, 40).size == portrait.size


class TestVariants:
    def test_phone_sizes(self, portrait):
        for size in PHONE_SIZES:
            assert phone_variant(portrait, size).size == size

    def test_ipad_default_size(self, portrait):
        assert ipad_variant(portrait).size == IPAD_SIZE == (2048, 2732)

    def test_ipad_custom_size(self, portrait):
        assert ipad_variant(portrait, (300, 400)).size == (300, 400)

    def test_desktop_sizes(self, portrait):
        for size in DESKTOP_SIZES:
            assert desktop_variant(portrait, size).size == size

    def test_desktop_custom_size_is_rgb(self, portrait):
        out = desktop_variant(portrait, (640, 360))
        assert out.size == (640, 360)
        assert out.mode == "RGB"


class TestStickerSheet:
    def test_transparent_background_and_size(self, four_portraits):
        sheet = sticker_sheet(four_portraits, size=(512, 683))
        assert sheet.size == (512, 683)
        assert sheet.mode == "RGBA"
        # Corners stay fully transparent.
        assert sheet.getpixel((0, 0))[3] == 0
        assert sheet.getpixel((511, 682))[3] == 0
        # Somewhere in the middle there is an opaque card.
        alphas = sheet.getchannel("A")
        assert alphas.getextrema()[1] == 255

    def test_single_image(self, portrait):
        sheet = sticker_sheet([portrait], size=(512, 683))
        assert sheet.size == (512, 683)

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            sticker_sheet([])


class TestPreview:
    def test_cover_size_without_font(self, four_portraits):
        # No font path: must fall back to Pillow's default, not raise.
        cover = preview_cover(four_portraits, "Test Set", "subtitle", size=(621, 830))
        assert cover.size == (621, 830)
        assert cover.mode == "RGB"

    def test_cover_with_missing_font_path_falls_back(self, four_portraits):
        cover = preview_cover(
            four_portraits,
            "Test Set",
            size=(621, 830),
            font="/nonexistent/font.ttf",
            font_bold="/nonexistent/font-bold.ttf",
        )
        assert cover.size == (621, 830)

    def test_flat_size(self, four_portraits):
        assert preview_flat(four_portraits, size=(800, 500)).size == (800, 500)

    def test_load_font_fallback(self):
        assert load_font(None, 32) is not None
        assert load_font("/nonexistent/font.ttf", 32) is not None
