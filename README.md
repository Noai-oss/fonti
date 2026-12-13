# Fonti

Fonti is a command-line tool for managing fonts on Windows. Install a whole font family in one command or choose individual files in the terminal.

Fonti supports `.ttf`, `.otf`, `.ttc`, and `.otc` files. You can install fonts from local files, folders, ZIP archives, or direct HTTPS links to fonts and ZIPs.

## Quick start

Fonti requires Python 3.13 or later. Installing fonts for your account requires Windows 10 version 1809 or later.

With [uv](https://docs.astral.sh/uv/getting-started/installation/) installed, run this command in PowerShell to install [Fonti from PyPI](https://pypi.org/project/fonti/).

```powershell
uv tool install fonti
```

Replace `.\Regular.ttf` with the path to your font. Preview the name Windows will use, install the font for your account, then check that it appears in the list.

```powershell
fonti info .\Regular.ttf
fonti install .\Regular.ttf
fonti list
```

## Choose fonts interactively

Use `--select` (or `-s`) to pick the weights you want from a font family without unpacking the ZIP yourself.

```powershell
fonti install --select .\Family.zip
```

Use **↑** and **↓** to move, **Space** to check individual files, and **Enter** to install the checked files. Press **Esc** to cancel.

See the [CLI guide](https://github.com/Noai-oss/fonti/blob/main/docs/cli.md) for download examples, replacement rules, system-wide installation, and removal.

## Development

Run the tests and inspect the install options from the repository root on Windows.

```powershell
uv run --locked pytest
uv run --locked fonti install --help
```
