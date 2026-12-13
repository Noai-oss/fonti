# Fonti

Install and manage Windows fonts from PowerShell. Install a whole family in one command or choose individual files with `--select`. Fonti accepts files, folders, ZIP archives, and direct HTTPS links to fonts or ZIPs. Supported formats include `.ttf`, `.otf`, `.ttc`, and `.otc`.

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

## Choose fonts before installing

From a Windows checkout, open a ZIP in the terminal picker with `-s` or `--select`.

```powershell
uv run --locked fonti install --select .\Family.zip
```

Move with **↑** and **↓**, press **Space** to toggle a file, or press **A** to select or clear all available files. **Enter** installs the checked files. **Esc** cancels. Fonti only asks for confirmation when `--replace` would overwrite an existing file. Without `--select`, installation runs without prompting.

Current-user installation requires Windows 10 version 1809 or later. See the [CLI guide](docs/cli.md) for release ZIPs, conflict handling, removal, and exit codes.

## Development

Run the tests and check the CLI from a Windows checkout.

```powershell
uv run --locked pytest
uv run --locked fonti --help
```
