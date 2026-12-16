"""End-to-end tests: synthetic sources in, complete set + zip out."""

from __future__ import annotations

import zipfile
from pathlib import Path

import pytest
from PIL import Image

from wallpaper_kit.cli import main
from wallpaper_kit.core import find_source_images, package_set

from conftest import gradient_image


@pytest.fixture
def source_dir(tmp_path: Path) -> Path:
    """Four synthetic sources in mixed supported formats."""
    src = tmp_path / "artwork"
    src.mkdir()
    gradient_image(seed=0).save(src / "piece_01.png")
    gradient_image(seed=1).save(src / "piece_02.jpg")
    gradient_image(seed=2).save(src / "piece_03.jpeg")
    gradient_image(seed=3).save(src / "piece_04.webp")
    (src / "notes.txt").write_text("not an image", encoding="utf-8")
    return src


def test_find_source_images_filters_and_sorts(source_dir):
    names = [p.name for p in find_source_images(source_dir)]
    assert names == ["piece_01.png", "piece_02.jpg", "piece_03.jpeg", "piece_04.webp"]


def test_find_source_images_uses_source_subdir(tmp_path):
    nested = tmp_path / "set" / "source"
    nested.mkdir(parents=True)
    gradient_image().save(nested / "a.png")
    assert [p.name for p in find_source_images(tmp_path / "set")] == ["a.png"]


def test_cli_end_to_end(source_dir, tmp_path, capsys):
    out = tmp_path / "dist"
    rc = main(
        [
            str(source_dir),
            "--output",
            str(out),
            "--name",
            "test-set",
            "--title",
            "Test Set",
        ]
    )
    assert rc == 0
    assert "Packaged 4 source image(s)" in capsys.readouterr().out

    set_dir = out / "test-set"
    expected = [
        "phone/phone_01_1290x2796.jpg",
        "phone/phone_04_1080x2400.jpg",
        "ipad/ipad_01_2048x2732.jpg",
        "ipad/sticker-sheet_2048x2732.png",
        "desktop/desktop_01_3840x2160.jpg",
        "desktop/desktop_04_2560x1440.jpg",
        "preview/preview_1242x1660.jpg",
        "preview/preview-flat_1600x1000.jpg",
        "README.txt",
    ]
    for relative in expected:
        assert (set_dir / relative).is_file(), relative

    # 4 sources x (2 phone + 1 ipad + 2 desktop) + sticker + 2 previews + note.
    all_files = [p for p in set_dir.rglob("*") if p.is_file()]
    assert len(all_files) == 4 * 5 + 4

    # Spot-check real pixel dimensions and sticker transparency.
    with Image.open(set_dir / "phone/phone_01_1290x2796.jpg") as im:
        assert im.size == (1290, 2796)
    with Image.open(set_dir / "ipad/sticker-sheet_2048x2732.png") as im:
        assert im.mode == "RGBA"
        assert im.getpixel((0, 0))[3] == 0

    zip_path = out / "test-set.zip"
    assert zip_path.is_file()
    with zipfile.ZipFile(zip_path) as archive:
        names = set(archive.namelist())
    assert "test-set/README.txt" in names
    assert "test-set/phone/phone_01_1290x2796.jpg" in names
    assert len(names) == len(all_files)


def test_cli_no_zip(source_dir, tmp_path):
    out = tmp_path / "dist"
    assert main([str(source_dir), "-o", str(out), "--name", "s", "--no-zip"]) == 0
    assert (out / "s").is_dir()
    assert not (out / "s.zip").exists()


def test_cli_empty_source_dir_fails(tmp_path, capsys):
    empty = tmp_path / "empty"
    empty.mkdir()
    assert main([str(empty), "-o", str(tmp_path / "dist")]) == 1
    assert "no source images" in capsys.readouterr().err


def test_cli_missing_source_dir_fails(tmp_path):
    assert main([str(tmp_path / "nope")]) == 1


def test_cli_rejects_bad_focus_y(source_dir):
    with pytest.raises(SystemExit):
        main([str(source_dir), "--focus-y", "1.5"])


def test_package_set_defaults_name_from_directory(source_dir, tmp_path):
    result = package_set(source_dir, tmp_path / "dist")
    assert result.output_dir.name == "artwork"
    assert result.source_count == 4
    assert result.zip_path is not None and result.zip_path.is_file()
