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

Some releases bundle static and variable fonts that register under the same name. Use `info` to spot duplicate registry names. To pick a variant, open the ZIP in the desktop app and select individual files, or extract it locally and pass the desired files to `fonti install`.

## Inspecting and removing fonts

Use `info` on a path or HTTPS download link to see the names Fonti will register. Use `list` to find installed fonts by name or filename. Its optional keyword is a case-insensitive, literal substring.

To uninstall a font, copy its exact filename or installed name from `list`. Quote names containing spaces. You can pass several targets. Fonti checks every target before removing any of them. If a filename is ambiguous, use the installed name. Files shared by other entries in the same scope and originals outside its font directory are preserved. To remove a system font, add `--system` in an elevated PowerShell window.

## Using Fonti in scripts

- `install` exits with code `0` when every input was installed or already present. A conflict, an input with no supported fonts, or a write failure stops the batch and returns a nonzero code. The error goes to stderr, and earlier successful installs remain in place.
- If Windows cannot activate a font immediately, Fonti reports a warning. The file and registration are in place, and a restart may be needed before apps can use it.
- `list` returns exit code `0` and prints nothing when its search has no matches.
