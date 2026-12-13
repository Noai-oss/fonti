# Fonti command-line guide

Install the Python CLI with `uv tool install fonti`, then run these commands in PowerShell. To use the version in a checkout, run `uv run --locked fonti` in place of `fonti`.

## Install a font family from a release ZIP

Use the ZIP download link from the [LXGW WenKai v1.530 release](https://github.com/lxgw/LxgwWenKai/releases/tag/v1.530). Preview the fonts, install them for your account, then list the installed entries.

```powershell
$url = 'https://github.com/lxgw/LxgwWenKai/releases/download/v1.530/lxgw-wenkai-v1.530.zip'
fonti info "$url"
fonti install "$url"
fonti list WenKai
```

The archive includes Light, Regular, and Medium weights for both LXGW WenKai and LXGW WenKai Mono. Look for six matching rows. Each shows an installed name and a filename, separated by a tab. One of them is the Regular weight.

```text
LXGW WenKai (TrueType)	LXGWWenKai-Regular.ttf
```

**Optional cleanup.** To remove just the Regular font shown above, pass its exact filename. The other five fonts from the archive will still appear in the list.

```powershell
fonti remove 'LXGWWenKai-Regular.ttf'
fonti list WenKai
```

## Installing fonts

Pass a directory to include its subdirectories, or give several files in one command.

```powershell
fonti install .\fonts
fonti install .\Regular.ttf .\Bold.ttf
```

To try local ZIP support from this checkout, pass the archive path directly.

```powershell
uv run --locked fonti info .\Family.zip
uv run --locked fonti install .\Family.zip
```

Both `info` and `install` accept direct HTTPS links to individual fonts or ZIP files. For a GitHub release, copy the asset's download link. You can mix local paths and URLs in one `install` command. Each command downloads its own temporary copy and cleans it up afterward.

Downloads are limited to 256 MiB each. Fonti extracts stored or Deflate-compressed fonts from ZIP subdirectories and skips macOS metadata. A ZIP can contain up to 4,096 entries, 4 MiB of central directory metadata, and 512 MiB of expanded fonts. Font paths can be nested up to 64 directories deep.

Current-user installs require Windows 10 version 1809 or later. To install for everyone, open PowerShell as administrator and use `--system`.

```powershell
fonti install .\fonts --system
fonti list --system
```

You can rerun an install. Fonti skips identical, registered files and finishes registration if a previous run stopped after copying. Use `--replace` to overwrite a file with the same filename and different contents. If the font name already points to another file, use `list` to find the conflicting entry.

## Choosing files interactively

Some releases bundle static and variable fonts that register under the same name. Use `--select` to choose one variant directly from the ZIP. You can also combine sources in one selection.

```powershell
uv run --locked fonti install --select .\Family.zip
uv run --locked fonti install .\fonts "$url" -s
```

The picker starts with no files checked. Each row shows the font name and file format. Move the cursor to see the source number, file path, and any reason the file is unavailable. Downloads and extracted files stay available until the command finishes or you cancel.

| Key | Action |
| --- | --- |
| ↑ / ↓ | Move the cursor without changing the selection. |
| Space | Check or uncheck the current file. |
| A | Select all available files, or clear them if all are checked. |
| Enter | Install checked files in display order. With nothing checked, the picker stays open. |
| Esc / Ctrl+C | Cancel the selection and exit with code `130`. |

Rows marked `[-]` are unavailable. Fonti skips identical installed fonts and disables unreadable files and unresolved conflicts. If all files are already installed, it exits successfully without opening the picker. If two checked files would use the same filename or registry name, choose one before continuing.

Use `--system` to review and install for all users. With `--replace`, files that would overwrite different contents are marked **Overwrite**. Press **Y** to approve those replacements or **N** or **Enter** to return to the list without writing anything. Fonti checks for conflicts again during installation.

## Inspecting and removing fonts

Use `info` on a path or HTTPS download link to see the names Fonti will register. Use `list` to find installed fonts by name or filename. Its optional keyword is a case-insensitive, literal substring.

To uninstall a font, copy its exact filename or installed name from `list`. Quote names containing spaces. You can pass several targets. Fonti checks every target before removing any of them. If a filename is ambiguous, use the installed name. Files shared by other entries in the same scope and originals outside its font directory are preserved. To remove a system font, add `--system` in an elevated PowerShell window.

## Using Fonti in scripts

- Omit `--select` for unattended installs. The picker requires a terminal for stdin, stdout, and stderr. Redirecting any of them with `--select` returns code `2` before Fonti opens the sources.
- `install` exits with code `0` when every input was installed or already present. A conflict, an input with no supported fonts, or a write failure stops the batch and returns a nonzero code. The error goes to stderr, and earlier successful installs remain in place.
- If Windows cannot activate a font immediately, Fonti reports a warning. The file and registration are in place, and a restart may be needed before apps can use it.
- `list` returns exit code `0` and prints nothing when its search has no matches.
