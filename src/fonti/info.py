from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

from fonti.meta import kind, reg_name
from fonti.scan import find
from fonti.sources import local_source


class FontInfo(NamedTuple):
    path: Path
    name: str
    kind: str


class FailedScan(NamedTuple):
    path: Path
    error: OSError | ValueError


def scan_fonts(source: Path) -> Iterator[FontInfo | FailedScan]:
    for path in find(source):
        try:
            row = FontInfo(path, reg_name(path), kind(path))
        except (OSError, ValueError) as exc:
            row = FailedScan(path, exc)
        yield row


def show_info(source: str | Path) -> None:
    """Show metadata from a font source and print the calculated registry name."""
    any_found = False

    with local_source(source) as path:
        # Downloads and ZIP members should be displayed relative to their staging area.
        relative_root = None
        if path != Path(source):
            relative_root = path if path.is_dir() else path.parent
        for font in scan_fonts(path):
            any_found = True
            print(font.path.relative_to(relative_root) if relative_root else font.path)
            if isinstance(font, FailedScan):
                raise font.error
            print(f"  Registry name: {font.name}")
            print(f"  Kind: {font.kind}")

    if not any_found:
        print(f"No supported font files found in: {source}")
