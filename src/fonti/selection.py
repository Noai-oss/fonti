import sys
from collections.abc import Sequence
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

import typer
from prompt_toolkit import Application
from prompt_toolkit.formatted_text import FormattedText
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.keys import Keys
from prompt_toolkit.layout import HSplit, Layout, Window
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.layout.dimension import Dimension
from prompt_toolkit.output import create_output

from fonti.info import FailedScan, scan_fonts
from fonti.install import check_environment, check_install, install_and_report
from fonti.ls import find_installed_fonts
from fonti.sources import is_https, local_source
from fonti.win.reg import get_font_install_dir


@dataclass(frozen=True)
class Choice:
    path: Path
    name: str
    location: str
    status: Literal[
        "", "Overwrite", "Already installed", "Invalid font", "Conflict"
    ] = ""
    reason: str = ""

    @property
    def enabled(self) -> bool:
        return self.status in ("", "Overwrite")


def _scan(
    paths: Sequence[str | Path], stack: ExitStack, system: bool, replace: bool
) -> list[Choice]:
    installed = list(find_installed_fonts(system))
    destination = get_font_install_dir(system)
    choices = []
    for index, source in enumerate(paths, 1):
        local = stack.enter_context(local_source(source)).resolve()
        folder = local.is_dir()
        label = (
            urlsplit(source).path.rsplit("/", 1)[-1]
            if is_https(source)
            else Path(source).name
        )
        before = len(choices)
        for font in scan_fonts(local):
            path = font.path
            location = (
                f"{index}. {label} / {path.relative_to(local)}"
                if folder
                else f"{index}. {path.name}"
            )
            if isinstance(font, FailedScan):
                choices.append(
                    Choice(path, path.name, location, "Invalid font", str(font.error))
                )
                continue
            try:
                plan = check_install(
                    path, font.name, destination / path.name, installed, replace=replace
                )
            except (OSError, ValueError) as exc:
                choices.append(Choice(path, font.name, location, "Conflict", str(exc)))
            else:
                status = (
                    "Already installed"
                    if plan.skip
                    else "Overwrite"
                    if plan.overwrite
                    else ""
                )
                choices.append(Choice(path, font.name, location, status))
        if len(choices) == before:
            raise ValueError(f"No supported fonts in '{label}'.")
    return choices


def _validate(chosen: list[Choice]) -> str:
    if not chosen:
        return "Select at least one font with Space."
    names = set()
    filenames = set()
    for item in chosen:
        if item.name.casefold() in names:
            return f"Choose only one file for {item.name}."
        if item.path.name.casefold() in filenames:
            return f"Choose only one file named {item.path.name}."
        names.add(item.name.casefold())
        filenames.add(item.path.name.casefold())
    return ""


def _choose(choices: list[Choice], system: bool) -> list[Choice]:
    available = {i for i, item in enumerate(choices) if item.enabled}
    cursor = min(available)
    selected: set[int] = set()
    message = ""
    confirming = False
    keys = KeyBindings()
    scope = "all users" if system else "current user"

    @keys.add("up")
    @keys.add("down")
    @keys.add(" ")
    @keys.add("a")
    @keys.add("A")
    def edit(event):
        nonlocal cursor, message
        if confirming:
            return
        message = ""
        key = event.key_sequence[0].key
        if key in ("up", "down"):
            cursor = (cursor + (1 if key == "down" else -1)) % len(choices)
        elif key == " ":
            if cursor in available:
                selected.symmetric_difference_update({cursor})
        elif selected == available:
            selected.clear()
        else:
            selected.update(available)

    @keys.add("enter")
    @keys.add("y")
    @keys.add("Y")
    @keys.add("n")
    @keys.add("N")
    def submit(event):
        nonlocal message, confirming
        key = event.key_sequence[0].key
        if confirming:
            if key not in ("y", "Y"):
                confirming = False
                message = (
                    "No files changed. Adjust the selection or press Esc to cancel."
                )
                return
        elif key != Keys.Enter:
            return
        chosen = [choices[i] for i in sorted(selected)]
        message = _validate(chosen)
        if message:
            return
        replacements = [item.path.name for item in chosen if item.status == "Overwrite"]
        if replacements and not confirming:
            confirming = True
            count = len(replacements)
            noun = "file" if count == 1 else "files"
            message = (
                f"Overwrite {count} existing {noun}? [y/N]  {', '.join(replacements)}"
            )
            return
        event.app.exit(result=chosen)

    @keys.add("escape", eager=True)
    @keys.add("c-c")
    @keys.add("c-d")
    def cancel(event):
        event.app.exit(result=[])

    def rows():
        text = FormattedText()
        for i, item in enumerate(choices):
            if i:
                text.append(("", "\n"))
            if i == cursor:
                text.append(("[SetCursorPosition]", ""))
            text.append(("bold ansicyan", "> " if i == cursor else "  "))
            mark = "[-]" if not item.enabled else "[x]" if i in selected else "[ ]"
            color = (
                "ansibrightblack"
                if not item.enabled
                else "ansigreen"
                if i in selected
                else ""
            )
            title = item.name.removesuffix(" (TrueType)")
            kind = item.path.suffix[1:].upper()
            text.append((color, f"{mark} {title}  {kind}"))
            if item.status:
                text.append(
                    (
                        "ansiyellow" if item.status != "Already installed" else color,
                        f"  {item.status}",
                    )
                )
        return text

    def details():
        item = choices[cursor]
        if message:
            return FormattedText([("ansiyellow bold", message)])
        return FormattedText(
            [
                ("", f"File: {item.location}"),
                ("ansiyellow", f"\n{item.reason}" if item.reason else ""),
            ]
        )

    def header():
        return f"Select fonts for {scope}  ({len(selected)}/{len(available)})"

    def hints():
        if confirming:
            return "Y Overwrite   N Back   Esc Cancel"
        return "↑↓ Move   Space Toggle   A All   Enter Install   Esc Cancel"

    menu = Window(
        FormattedTextControl(rows, focusable=True, show_cursor=False),
        height=Dimension(min=1, max=min(len(choices), 12)),
    )
    layout = HSplit(
        [
            Window(FormattedTextControl(header), height=1, style="bold ansicyan"),
            menu,
            Window(
                FormattedTextControl(details),
                height=Dimension(min=1, max=4),
                wrap_lines=True,
                dont_extend_height=True,
            ),
            Window(FormattedTextControl(hints), height=1, style="bold"),
        ]
    )
    app = Application[list[Choice]](
        layout=Layout(layout, focused_element=menu),
        key_bindings=keys,
        output=create_output(stdout=sys.stderr),
        erase_when_done=True,
    )
    return app.run()


def install_selected(
    paths: Sequence[str | Path], *, system: bool, replace: bool
) -> None:
    if not all(
        stream and stream.isatty() for stream in (sys.stdin, sys.stdout, sys.stderr)
    ):
        raise typer.BadParameter("--select requires an interactive terminal.")
    try:
        check_environment(system)
        with ExitStack() as stack:
            choices = _scan(paths, stack, system, replace)
            if not any(item.enabled for item in choices):
                if all(item.status == "Already installed" for item in choices):
                    typer.echo("All fonts are already installed.")
                    return
                for item in choices:
                    if item.reason:
                        typer.echo(f"{item.location}: {item.reason}", err=True)
                raise ValueError("No selectable fonts.")
            chosen = _choose(choices, system)
            if not chosen:
                raise typer.Exit(130)
            # A new conflict after preview must never be overwritten silently.
            confirmed = {item.path for item in chosen if item.status == "Overwrite"}
            install_and_report(
                (item.path for item in chosen), system=system, replace=confirmed
            )
    except (KeyboardInterrupt, EOFError):
        raise typer.Exit(130) from None
