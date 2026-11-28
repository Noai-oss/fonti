# Fonti

Install and manage fonts on Windows. The desktop app lets you choose fonts from a local folder. The command-line interface (CLI) also accepts HTTPS links to fonts and ZIP archives. Both support `.ttf`, `.otf`, `.ttc`, and `.otc`.

## Install the Python CLI

The CLI is a Python package on PyPI and requires Python 3.13 or later. Install it with uv from PowerShell. [Install uv](https://docs.astral.sh/uv/getting-started/installation/)

```powershell
uv tool install fonti
```

Use `fonti` to inspect a font, install it for your account, and list installed fonts.

```powershell
fonti info .\Regular.ttf
fonti install .\Regular.ttf
fonti list
```

For release ZIPs, conflict handling, removal, and exit codes, see the [CLI guide](docs/cli.md).

## Windows desktop app

### Build the GUI executable

On **x64 Windows**, run this in PowerShell from the repository root.

```powershell
uv run --locked --with pyinstaller==6.22.3 python desktop/build.py
```

The build writes **`dist\Fonti.exe`**. It bundles Python, Fonti, and the verified JadeView runtime. To use a local copy of the official Windows x64 SDK ZIP, append `--sdk-zip PATH`. [JadeView release](https://github.com/JadeViewDocs/JadeView/releases/tag/v3.0.0-beta.6)

### Install fonts from the window

Double-click `Fonti.exe`, click **Choose folder**, then check the fonts you want and click **Install selected**. The app scans subfolders and installs your selection for the current account. It requires Microsoft Edge WebView2 Runtime. Current-user installation requires Windows 10 version 1809 or later.

![Fonti scans a folder, installs the selected font, and skips it on a second install.](docs/desktop-demo.gif)

## Development

Run the tests and check the CLI from a Windows checkout.

```powershell
uv run --locked pytest
uv run --locked fonti --help
```
