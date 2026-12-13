import sys
from types import SimpleNamespace

import pytest
from prompt_toolkit.application import create_app_session
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

import fonti.install as installer
from fonti import info, selection
from fonti.__main__ import main
from fonti.ls import InstalledFont

UP = "\x1b[A"
DOWN = "\x1b[B"
ENTER = "\r"
ESC = "\x1b"
CTRL_C = "\x03"


@pytest.fixture
def terminal(monkeypatch, tmp_path):
    target = tmp_path / "installed"
    target.mkdir()
    installed = []
    calls = []
    scanned = []

    def read_name(path):
        scanned.append(path)
        if path.stem == "Broken":
            raise ValueError("invalid collection")
        return f"{path.stem} (TrueType)"

    def record(path, *, system, replace):
        calls.append((path.read_bytes(), system, replace))
        return installer.InstallResult(path, path.stem, "installed")

    monkeypatch.setattr(installer, "install_one", record)
    monkeypatch.setattr(installer, "broadcast_font_change", lambda: None)
    monkeypatch.setattr(installer, "is_admin", lambda: True)
    monkeypatch.setattr(installer, "get_windows_build_number", lambda: 19045)
    monkeypatch.setattr(info, "reg_name", read_name)
    monkeypatch.setattr(selection, "get_font_install_dir", lambda system: target)
    monkeypatch.setattr(selection, "find_installed_fonts", lambda system: installed)

    output = DummyOutput()
    monkeypatch.setattr(selection, "create_output", lambda **kw: output)

    def run(keys, *args):
        for stream in (sys.stdin, sys.stdout, sys.stderr):
            monkeypatch.setattr(stream, "isatty", lambda: True)
        with create_pipe_input() as pipe, create_app_session(input=pipe, output=output):
            # Stop a stalled prompt if the expected submission does not exit.
            pipe.send_text(keys + CTRL_C)
            return main(["install", *map(str, args)])

    return SimpleNamespace(
        run=run, calls=calls, target=target, installed=installed, scanned=scanned
    )


def test_empty_enter_and_navigation_never_select_the_cursor(terminal, tmp_path):
    (tmp_path / "A.ttf").write_bytes(b"a")
    (tmp_path / "B.ttf").write_bytes(b"b")
    keys = ENTER + DOWN + ENTER + " " + UP + ENTER
    assert terminal.run(keys, tmp_path, "-s") == 0
    assert terminal.calls == [(b"b", False, False)]


def test_select_across_folder_and_zip(zip_source, tmp_path, terminal, capsys):
    folder = tmp_path / "local"
    folder.mkdir()
    local = folder / "First.ttf"
    local.write_bytes(b"local")
    archive = zip_source(
        {
            "static/A.ttf": b"static",
            "static/B.otf": b"bold",
            "variable/C.ttf": b"variable",
        }
    )
    keys = "a" + DOWN * 2 + " " + ENTER
    assert terminal.run(keys, "--select", folder, archive, "--system", "--replace") == 0
    assert terminal.calls == [
        (b"local", True, False),
        (b"static", True, False),
        (b"variable", True, False),
    ]
    assert local.exists()
    assert len(terminal.scanned) == 4
    assert all(not path.exists() for path in terminal.scanned[1:])
    assert capsys.readouterr().out == "Installed: First\nInstalled: A\nInstalled: C\n"


@pytest.mark.parametrize("key", [ESC, CTRL_C])
def test_cancel_releases_archive(key, zip_source, terminal):
    archive = zip_source({"A.ttf": b"font"})
    assert terminal.run(" " + key, "-s", archive) == 130
    assert not terminal.calls
    assert len(terminal.scanned) == 1 and not terminal.scanned[0].exists()


def test_toggle_all_and_clear(terminal, zip_source):
    archive = zip_source({"A.ttf": b"a", "B.ttf": b"b"})
    assert terminal.run("Aa" + ENTER + " " + ENTER, "-s", archive) == 0
    assert terminal.calls == [(b"a", False, False)]


def test_disabled_items_cannot_be_selected(terminal, zip_source, monkeypatch):
    archive = zip_source(
        {
            "Already.ttf": b"same",
            "Broken.ttc": b"broken",
            "Conflict.ttf": b"new",
            "Good.otf": b"good",
            "Other.ttf": b"another",
        }
    )
    same = terminal.target / "Already.ttf"
    same.write_bytes(b"same")
    terminal.installed.extend(
        [
            InstalledFont("Already (TrueType)", same),
            InstalledFont("Other (TrueType)", terminal.target / "different.ttf"),
        ]
    )
    (terminal.target / "Conflict.ttf").write_bytes(b"old")
    choose = selection._choose

    def check_status(choices, system):
        assert [item.status for item in choices] == [
            "Already installed",
            "Invalid font",
            "Conflict",
            "",
            "Conflict",
        ]
        assert "--replace" in choices[2].reason
        assert "already points" in choices[4].reason
        return choose(choices, system)

    monkeypatch.setattr(selection, "_choose", check_status)
    assert terminal.run("a" + UP + " " + ENTER, "-s", archive) == 0
    assert terminal.calls == [(b"good", False, False)]


@pytest.mark.parametrize("answer", ["n", ENTER])
def test_decline_overwrite_returns_to_menu_without_writes(terminal, zip_source, answer):
    archive = zip_source({"A.ttf": b"new", "B.ttf": b"b"})
    (terminal.target / "A.ttf").write_bytes(b"old")
    keys = "a" + ENTER + answer + " " + ENTER
    assert terminal.run(keys, "-s", archive, "--replace") == 0
    assert terminal.calls == [(b"b", False, False)]


def test_confirm_only_the_actual_overwrite(terminal, zip_source):
    archive = zip_source({"A.ttf": b"new", "B.ttf": b"b"})
    (terminal.target / "A.ttf").write_bytes(b"old")
    assert terminal.run("a" + ENTER + "Y", "-s", archive, "--replace") == 0
    assert terminal.calls == [(b"new", False, True), (b"b", False, False)]


def test_duplicate_variants_must_be_resolved_before_writes(terminal, zip_source):
    archive = zip_source({"static/A.ttf": b"one", "variable/A.ttf": b"two"})
    assert terminal.run("a" + ENTER + " " + ENTER, "-s", archive) == 0
    assert terminal.calls == [(b"two", False, False)]


def test_all_installed_exits_without_prompt(terminal, tmp_path, capsys):
    source = tmp_path / "A.ttf"
    source.touch()
    same = terminal.target / source.name
    same.touch()
    terminal.installed.append(InstalledFont("A (TrueType)", same))
    assert terminal.run("", source, "--select") == 0
    assert "already installed" in capsys.readouterr().out
    assert not terminal.calls


def test_invalid_collection_exits_without_prompt(terminal, zip_source, capsys):
    archive = zip_source({"Broken.ttc": b"bad"})
    assert terminal.run("", archive, "-s") == 1
    assert "invalid collection" in capsys.readouterr().err
    assert not terminal.calls
    assert not terminal.scanned[0].exists()


def test_partial_install_closes_archive_on_conflict(
    zip_source, terminal, monkeypatch, capsys
):
    archive = zip_source({"A.ttf": b"a", "B.ttf": b"b", "C.ttf": b"c"})
    record = installer.install_one

    def conflict(path, **kwargs):
        if path.name == "B.ttf":
            raise ValueError("new conflict")
        return record(path, **kwargs)

    monkeypatch.setattr(installer, "install_one", conflict)
    assert terminal.run("a" + ENTER, "--select", archive) == 1
    assert "new conflict" in capsys.readouterr().err
    assert terminal.calls == [(b"a", False, False)]
    assert all(not path.exists() for path in terminal.scanned)


def test_noninteractive_rejected_before_opening_source(capsys, monkeypatch):
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
    assert main(["install", "--select", "not-found.zip"]) == 2
    assert "interactive terminal" in capsys.readouterr().err
