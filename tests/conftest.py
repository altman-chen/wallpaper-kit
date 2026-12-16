"""Shared synthetic-image helpers for the test suite."""

from __future__ import annotations

import pytest
from PIL import Image


def gradient_image(width: int = 600, height: int = 1000, seed: int = 0) -> Image.Image:
    """A small vertical-gradient image; no binary fixtures needed."""
    im = Image.new("RGB", (width, height))
    pixels = im.load()
    for y in range(height):
        t = y / max(1, height - 1)
        colour = (
            round(60 + 160 * t + seed * 10) % 256,
            round(120 + 80 * (1 - t)) % 256,
            round(200 - 120 * t) % 256,
        )
        for x in range(width):
            pixels[x, y] = colour
    return im


@pytest.fixture
def portrait() -> Image.Image:
    return gradient_image()


@pytest.fixture
def four_portraits() -> list[Image.Image]:
    return [gradient_image(seed=i) for i in range(4)]
