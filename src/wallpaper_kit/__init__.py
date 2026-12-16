"""wallpaper-kit: package portrait artwork into multi-device wallpaper sets."""

from .core import (
    DESKTOP_SIZES,
    IPAD_SIZE,
    PHONE_SIZES,
    PackageResult,
    cover_crop,
    desktop_variant,
    find_source_images,
    ipad_variant,
    package_set,
    phone_variant,
    preview_cover,
    preview_flat,
    rounded,
    sticker_sheet,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "PHONE_SIZES",
    "IPAD_SIZE",
    "DESKTOP_SIZES",
    "PackageResult",
    "cover_crop",
    "rounded",
    "phone_variant",
    "ipad_variant",
    "desktop_variant",
    "sticker_sheet",
    "preview_cover",
    "preview_flat",
    "find_source_images",
    "package_set",
]
