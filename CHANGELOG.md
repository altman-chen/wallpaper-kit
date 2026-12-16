# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-16

### Added

- Initial release, generalised from a private set-packaging script used
  for illustrated wallpaper sets.
- `wallpaper-kit` CLI: package a directory of portrait source images
  (png/jpg/jpeg/webp) into phone, iPad and desktop variants, a
  transparent sticker sheet, preview images, a bilingual usage note and
  a zip archive.
- Cover-crop with `--focus-y` vertical focus control.
- Optional preview fonts (`--font` / `--font-bold`) with graceful
  fallback to Pillow's default font.
- Python API (`package_set`, `cover_crop`, `desktop_variant`, ...) and a
  synthetic sample-image generator under `examples/`.
- Test suite covering crop focus boundaries, transparency, variant
  sizes and an end-to-end CLI packaging run.
