# Fonti

Install and manage fonts on Windows. Open a folder, a local ZIP, or a direct HTTPS link to a font or ZIP. The desktop app lets you select individual fonts. The Python CLI also accepts individual font paths and can install a whole font family in one command. Both support `.ttf`, `.otf`, `.ttc`, and `.otc`.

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

Double-click `Fonti.exe`. Use **Choose folder** for a directory, **Open ZIP** for a local archive, or **Open URL** for a direct HTTPS download such as a GitHub release asset. Check the fonts you want, then click **Install selected** to install them for your account.

Fonti keeps the downloaded or extracted files while you review and install them. Opening another source or closing the window releases those temporary files. The desktop app requires Microsoft Edge WebView2 Runtime. Current-user installation requires Windows 10 version 1809 or later.

![Fonti opens the Meadow Sans ZIP, installs only Regular, and skips it on a second install.](docs/desktop-demo.gif)

## Development

Run the tests and check the CLI from a Windows checkout.

```powershell
uv run --locked pytest
uv run --locked fonti --help
```
