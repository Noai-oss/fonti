# Fonti command-line guide

Install Fonti with `uv tool install fonti`, then run the examples in PowerShell on Windows.

## Install a font family from a download link

Use a direct HTTPS link to a font or ZIP file. For GitHub releases, copy the download link for the asset. This example uses the [LXGW WenKai v1.530 release](https://github.com/lxgw/LxgwWenKai/releases/tag/v1.530).

```powershell
$url = 'https://github.com/lxgw/LxgwWenKai/releases/download/v1.530/lxgw-wenkai-v1.530.zip'
fonti info "$url"
fonti install "$url"
fonti list WenKai
```

`info` shows the names Windows will register without installing anything. `install` downloads its own copy and installs the fonts for your account. Each command cleans up its temporary files when it finishes.

The archive contains Light, Regular, and Medium weights for both LXGW WenKai and LXGW WenKai Mono. After installation, `list` should show six entries from the archive. Each row contains the registered name and filename separated by a tab.

```text
LXGW WenKai (TrueType)	LXGWWenKai-Regular.ttf
```

## Install local files

Pass one or more font files, a folder, or a ZIP archive. Fonti scans folders recursively for font files. To include a ZIP inside a folder, pass the archive path explicitly. You can combine local paths and HTTPS links in one `install` command.

These examples install all the fonts in each source. To choose a subset, [open the picker](#choose-individual-files) instead.

```powershell
fonti install .\Regular.ttf .\Bold.ttf
fonti install .\fonts
fonti install .\Collection.zip
```

## Choose individual files

Use `--select` or `-s` with a source that contains fonts you haven't installed yet. For example, if a ZIP contains static and variable fonts that share a Windows registry name, you can pick one variant. Run `info` to preview the names without installing anything.

```powershell
fonti info .\Family.zip
fonti install --select .\Family.zip
```

You can also choose files from several sources in one session.

```powershell
fonti install -s .\DisplayFonts .\MoreFonts.zip
```

The picker starts with nothing checked. The cursor (`>`) shows which file you're viewing. Only files marked `[x]` will be installed. The detail line shows the filename and its location. For multiple sources, the number next to the path matches the order of the arguments.

| Key | Action |
| --- | --- |
| ↑ / ↓ | Move the cursor without changing the selection. |
| Space | Check or uncheck the current file. |
| A | Check all available files. Press again to clear the selection. |
| Enter | Install checked files in display order. If nothing is checked, the picker stays open. |
| Esc / Ctrl+C | Cancel and exit with code `130`. |

Rows marked `[-]` are unavailable. Fonti labels them **Already installed**, **Invalid font**, or **Conflict**. Move to an invalid or conflicting file to see the reason.

If you run the picker again after installing only some files, you can still choose from the remaining ones. If every file is already registered with identical contents, Fonti prints `All fonts are already installed.` and exits with code `0` without opening the picker.

If two checked files have the same filename or registry name, uncheck one to continue. Fonti keeps downloaded and extracted files available until you finish or cancel.

## Handle conflicts and replacements

Fonti skips files that are identical and already registered. If a previous install copied a file but stopped before registering it, running the command again completes registration.

When the destination file has different contents, use `--replace` only if you intend to overwrite it.

- **With `--select`**, Fonti marks affected files **Overwrite**. If you check any of them and press Enter, Fonti asks for confirmation before installing any files. Press **Y** to proceed. Press **N** or **Enter** to return to the picker without making changes.
- **Without `--select`**, `--replace` allows overwrites without prompting.

Fonti checks for conflicts again at installation time. Even with `--replace`, it won't redirect a registered name to a different file or overwrite a file registered under another name. Use `fonti list` to identify the existing entry.

## List and remove fonts

Run `fonti list` to see the fonts installed for your account. An optional search term matches any part of a registered name or filename, ignoring case. To remove a font, copy its exact filename or registered name from the output. Quote names that contain spaces.

```powershell
fonti list WenKai
fonti remove 'LXGWWenKai-Regular.ttf'
```

This removes only the Regular weight of LXGW WenKai. If a filename matches several entries, use the registered name instead. You can pass multiple targets to `remove`. Fonti checks all targets before removing any of them. It preserves files used by other entries in the same scope and files outside the font installation directory.

## Manage fonts for all users

By default, `install`, `list`, and `remove` apply to your account. Installing fonts for your account requires Windows 10 version 1809 or later.

Use `--system` to work with system fonts. Open PowerShell as administrator to install or remove them. You can combine `--system` with `--select` during installation.

```powershell
fonti install .\fonts --system
fonti list --system
```

## Use Fonti in scripts

Omit `--select` for unattended installs. The picker requires a terminal for standard input, output, and error. If any of these streams are redirected, `--select` exits before opening any sources.

| Exit code | Meaning |
| --- | --- |
| `0` | The command succeeded. This includes an install where all fonts were already present and a search with no matches. |
| `1` | An operation failed, for example because of a conflict, an empty install source, or a write error. |
| `2` | Invalid command usage, including `--select` without an interactive terminal. |
| `130` | The user cancelled the picker. |

Installation stops at the first error and reports it on standard error. Fonts installed earlier in the batch remain installed. If Windows cannot activate a newly registered font immediately, Fonti prints a warning. You may need to restart Windows before applications can use the font.

## Download and ZIP limits

Each download is limited to 256 MiB. Fonti reads uncompressed and Deflate-compressed font files, including files in subfolders, and skips macOS metadata. Each ZIP can contain up to 4,096 entries, 4 MiB of central directory metadata, and 512 MiB of uncompressed font data. Font paths can be nested up to 64 folders deep.
