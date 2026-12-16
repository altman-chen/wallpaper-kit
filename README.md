# wallpaper-kit

Turn a handful of portrait artworks into a ready-to-share wallpaper set:
phone, iPad and desktop variants, a transparent sticker sheet for
journaling apps, preview images, a usage note — all zipped up in one
command.

This tool grew out of a real workflow: packaging illustrated wallpaper
sets (originally four portrait pieces per set) for phones, iPads and
desktops without hand-cropping every size in an image editor.

## Features

- **Cover-crop with focus control** — images are scaled to fill each
  target size (like CSS `background-size: cover`); `--focus-y` decides
  whether the crop keeps the top, the bottom, or somewhere in between,
  which matters when the subject of the artwork sits low in the frame.
- **Three device families** — phone (1290×2796, 1080×2400), iPad
  (2048×2732) and desktop (3840×2160, 2560×1440). Desktop variants put
  the artwork in a rounded card on the right over a blurred backdrop, so
  the left side stays calm for icons.
- **Transparent sticker sheet** — a 2048×2732 PNG of rounded cards on a
  transparent background, ready to import into GoodNotes, Notability and
  similar journaling apps.
- **Preview images** — a 3:4 cover with title/subtitle and a landscape
  flat-lay, for shop listings or social posts. Fonts are optional; when
  none is given (or the path is unreadable) Pillow's default font is used.
- **Zip packaging** — the whole set plus a bilingual (EN/中文) usage note
  is archived into a single `.zip`.

Input formats: PNG, JPG/JPEG and WebP. Output folders and file names are
plain English (`phone/`, `ipad/`, `desktop/`, `preview/`) so the archive
unpacks cleanly on any system.

## Installation

Requires Python 3.10 or newer.

```bash
git clone https://github.com/altman-chen/wallpaper-kit.git
cd wallpaper-kit
pip install .
```

For development (includes the test suite):

```bash
pip install -e ".[dev]"
pytest
```

## Usage

Point the CLI at a directory of portrait source images:

```bash
wallpaper-kit ./my-artwork --name spring-set --title "Spring Set"
```

If the directory itself contains no images but has a `source/`
subdirectory, that subdirectory is used instead.

No artwork handy? Generate synthetic sample images and package those:

```bash
python examples/make_sample_images.py
wallpaper-kit examples/sample-images --name sample-set --title "Sample Set"
```

### Options

| Option | Default | Description |
| --- | --- | --- |
| `source` (positional) | — | Directory of source images (png/jpg/jpeg/webp) |
| `-o`, `--output` | `dist` | Output directory |
| `--name` | source directory name | Set name for the output folder and zip |
| `--title` | set name | Title drawn on the preview cover |
| `--subtitle` | `Phone + iPad + Desktop wallpaper set` | Subtitle on the preview cover |
| `--focus-y` | `0.72` | Vertical crop focus for phone variants: `0.0` keeps the top, `1.0` keeps the bottom |
| `--font` | Pillow default | TrueType font path for the preview subtitle |
| `--font-bold` | `--font`, then Pillow default | Bold TrueType font path for the preview title |
| `--quality` | `92` | JPEG quality (1–100) |
| `--no-zip` | off | Skip creating the zip archive |
| `--version` | — | Print the version and exit |

Tip: for artwork whose subject is near the bottom (a character sitting
in a scene, say), keep `--focus-y` around `0.7`–`0.9`; for sky-heavy or
top-weighted pieces, lower it toward `0.3`.

### Output structure

```text
dist/
├── spring-set.zip
└── spring-set/
    ├── README.txt                  # usage note (English + 中文)
    ├── phone/
    │   ├── phone_01_1290x2796.jpg
    │   ├── phone_01_1080x2400.jpg
    │   └── ...
    ├── ipad/
    │   ├── ipad_01_2048x2732.jpg
    │   ├── ...
    │   └── sticker-sheet_2048x2732.png
    ├── desktop/
    │   ├── desktop_01_3840x2160.jpg
    │   ├── desktop_01_2560x1440.jpg
    │   └── ...
    └── preview/
        ├── preview_1242x1660.jpg
        └── preview-flat_1600x1000.jpg
```

### Python API

Everything the CLI does is available as a library:

```python
from wallpaper_kit import package_set, cover_crop, desktop_variant

result = package_set(
    "my-artwork",
    "dist",
    name="spring-set",
    title="Spring Set",
    focus_y=0.8,
)
print(result.zip_path, result.source_count, len(result.files))
```

## 中文说明

wallpaper-kit 把一组竖版源图一键打包成壁纸套图：手机（1290×2796 /
1080×2400）、iPad（2048×2732，附透明底手帐贴纸页 PNG）、电脑桌面
（3840×2160 / 2560×1440）三种规格，外加预览主图、使用说明和 zip
压缩包。

```bash
pip install .
wallpaper-kit ./my-artwork --name spring-set --title "春日套图"
```

- 源图目录支持 png / jpg / jpeg / webp；目录为空时会自动改用其
  `source/` 子目录。
- `--focus-y` 控制纵向裁切重心：`0` 保留画面顶部，`1` 保留底部，
  主体在下半部的插画建议 `0.7`–`0.9`。
- `--font` / `--font-bold` 可指定预览图字体（例如思源黑体），不指定或
  路径不可用时自动回退到 Pillow 默认字体，不会报错。
- 输出目录与文件名均为英文，避免跨系统解压乱码；使用说明为中英双语。

## Contributing

Issues and pull requests are welcome — see
[CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE) © altman-chen
