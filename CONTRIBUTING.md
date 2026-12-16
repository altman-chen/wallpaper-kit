# Contributing

Thanks for your interest in wallpaper-kit! Bug reports, feature ideas and
pull requests are all welcome.

## Reporting bugs

Please open an issue with the bug report template and include:

- your operating system and Python version (`python --version`),
- the exact command you ran,
- what you expected to happen and what actually happened,
- if relevant, the size/format of the source images (no need to upload
  your artwork itself — a synthetic image that reproduces the problem is
  ideal).

## Suggesting features

Open an issue with the feature request template and describe the use case:
what set are you packaging, and what would the tool need to do? New output
sizes, layouts and formats are all fair game.

## Development setup

```bash
git clone https://github.com/altman-chen/wallpaper-kit.git
cd wallpaper-kit
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## Pull requests

- Keep changes focused: one fix or feature per PR.
- Add or update tests for behaviour you change; the suite must pass on
  Python 3.10 and 3.12 (CI checks both).
- Match the existing style: type hints on public functions, docstrings
  explaining *why*, no new runtime dependencies without discussion.
- Update `CHANGELOG.md` under an "Unreleased" heading.

## License

By contributing, you agree that your contributions will be licensed under
the [MIT License](LICENSE).
