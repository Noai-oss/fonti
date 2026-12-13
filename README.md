# Fonti

Fonti is a Windows command-line tool for installing, listing, and removing fonts. Install a whole family from a folder or ZIP archive, or [choose individual files](#choose-fonts-interactively) in the terminal.

Fonti supports `.ttf`, `.otf`, `.ttc`, and `.otc` files. It installs fonts for your account by default.

## Quick start

Fonti requires Python 3.13 or later. Installing fonts for your account requires Windows 10 version 1809 or later.

With [uv](https://docs.astral.sh/uv/getting-started/installation/) installed, run this command in PowerShell to install [Fonti from PyPI](https://pypi.org/project/fonti/).

```powershell
uv tool install fonti
```

Replace `.\Regular.ttf` with the path to your font. Preview the name Windows will use, install the font, then check that it appears in the list.

```powershell
fonti info .\Regular.ttf
fonti install .\Regular.ttf
fonti list
```

## Choose fonts interactively

To choose files from a local ZIP, run the repository version from the project root. [Fonti 0.1.1](https://pypi.org/project/fonti/0.1.1/) only accepts ZIPs over HTTPS and does not include the picker.

```powershell
uv run --locked fonti install --select .\Family.zip
```

Use **↑** and **↓** to move, **Space** to check individual files, and **Enter** to install the checked files. Press **Esc** to cancel. You can also use `-s` as shorthand for `--select`.

See the [CLI guide](docs/cli.md) for examples with download links, replacement rules, system-wide installation, and removal.

## Development

Run the tests and inspect the install options from the repository root on Windows.

```powershell
uv run --locked pytest
uv run --locked fonti install --help
```
