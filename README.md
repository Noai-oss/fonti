# Fonti

Install and manage fonts on Windows. The desktop app lets you choose fonts from a local folder. The command-line interface (CLI) also accepts HTTPS links to fonts and ZIP archives. Both support `.ttf`, `.otf`, `.ttc`, and `.otc`.

## Build the Windows executables

From the repository root on **x64 Windows**, run this in PowerShell. The checkout specifies Python 3.13 and uses uv to install the build dependencies. [Install uv](https://docs.astral.sh/uv/getting-started/installation/)

```powershell
uv run --locked --group build python tools/build.py
```

This builds both executables. To build just one, use the command in its row.

| Interface | Executable | Build individually |
| --- | --- | --- |
| Command line (CLI) | `dist\fonti-cli.exe` | `uv run --locked --group build python tools/build.py cli` |
| Desktop window (GUI) | `dist\Fonti.exe` | `uv run --locked --group build python tools/build.py gui` |

Both executables include Python and Fonti. The GUI build also downloads and verifies the pinned JadeView runtime. If you already have the official Windows x64 SDK ZIP, append `--sdk-zip PATH` to the GUI or combined build command. [JadeView release](https://github.com/JadeViewDocs/JadeView/releases/tag/v3.0.0-beta.6)

## Windows desktop app

Double-click `dist\Fonti.exe`, click **Choose folder**, then check the fonts you want and click **Install selected**. Fonti scans subfolders and installs the selection for your Windows account. The desktop app requires Microsoft Edge WebView2 Runtime. Current-user installation requires Windows 10 version 1809 or later.

![Fonti scans a folder, installs the selected font, and skips it on a second install.](docs/desktop-demo.gif)

## Command line

From the repository root, use the standalone CLI to inspect a font, install it, and list installed fonts.

```powershell
.\dist\fonti-cli.exe info .\Regular.ttf
.\dist\fonti-cli.exe install .\Regular.ttf
.\dist\fonti-cli.exe list
```

To install the CLI from PyPI, run `uv tool install fonti`. This gives you the `fonti` command for use from any directory. For release ZIPs, conflict handling, removal, and exit codes, see the [CLI guide](docs/cli.md).

## Development

Run the tests and check the CLI from a Windows checkout.

```powershell
uv run --locked pytest
uv run --locked fonti --help
```
