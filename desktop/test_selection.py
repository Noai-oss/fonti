from contextlib import closing
from pathlib import Path
from zipfile import ZipFile

import pytest
from main import Library

from fonti.info import FailedScan, FontInfo
from fonti.install import InstallResult


def test_scan_consumes_only_the_native_picker_selection(tmp_path, mocker):
    broken = tmp_path / "broken.zip"
    broken.write_bytes(b"incomplete")
    choose = mocker.patch("main.choose_local_source", side_effect=[tmp_path, broken])
    with closing(Library()) as library:
        assert library.pick_local(None, 7, archive=False) is True
        choose.assert_called_once_with(None, 7, archive=False)
        assert library.scan_id == 0
        preview = library.scan_picked()
        assert preview["source"] == str(tmp_path)
        with pytest.raises(ValueError, match="Choose"):
            library.scan_picked()

        assert library.pick_local(None, 7, archive=True) is True
        with pytest.raises(ValueError, match="broken.zip"):
            library.scan_picked()
        with pytest.raises(ValueError, match="Choose"):
            library.scan_picked()
        assert library.scan_id == preview["scanId"]


@pytest.mark.parametrize("outcome", [None, OSError("picker failed")])
def test_cancelled_or_failed_picker_clears_pending_choice(tmp_path, mocker, outcome):
    mocker.patch("main.choose_local_source", side_effect=[tmp_path, outcome])
    with closing(Library()) as library:
        previous = library.scan(tmp_path)
        assert library.pick_local(None, 7, archive=False) is True
        if outcome is None:
            assert library.pick_local(None, 7, archive=False) is False
        else:
            with pytest.raises(OSError, match="picker failed"):
                library.pick_local(None, 7, archive=False)
        with pytest.raises(ValueError, match="Choose"):
            library.scan_picked()
        assert library.scan_id == previous["scanId"]


def test_selection_is_bound_to_displayed_scan(tmp_path, monkeypatch):
    good = FontInfo(tmp_path / "ok.ttf", "Example (TrueType)", "TrueType")
    bad = FailedScan(tmp_path / "broken.ttf", ValueError("Invalid font"))
    monkeypatch.setattr("main.scan_fonts", lambda _: iter((bad, good)))
    calls = []

    def install(files, *, replace):
        calls.append((list(files), replace))
        yield InstallResult(good.path, good.name, "skipped")

    monkeypatch.setattr("main.install_files", install)
    library = Library()
    first = library.scan(tmp_path)
    assert first["fonts"][0] == {"path": "broken.ttf", "error": "Invalid font"}
    assert first["fonts"][1]["name"] == good.name
    second = library.scan(tmp_path)
    with pytest.raises(ValueError, match="source has changed"):
        library.install({"scanId": first["scanId"], "selected": [1]})

    for indexes in ([1, 0], [1, 2], [-1], [True], [1, 1], ["elsewhere.ttf"]):
        with pytest.raises(ValueError):
            library.install({"scanId": second["scanId"], "selected": indexes})
    with pytest.raises(ValueError):
        library.install(
            {"scanId": second["scanId"], "selected": [1], "replace": "false"}
        )
    assert calls == []

    response = library.install({"scanId": second["scanId"], "selected": [1]})
    assert calls == [([good.path], False)]
    assert response == {"results": [{"index": 1, "status": "skipped", "message": ""}]}


@pytest.mark.parametrize("kind", ["local-zip", "remote-zip", "remote-font"])
def test_installs_from_preview_and_releases_it_on_switch_and_close(
    tmp_path, monkeypatch, kind
):
    monkeypatch.setattr("fonti.info.reg_name", lambda path: path.stem)
    archive = tmp_path / "family.zip"
    with ZipFile(archive, "w") as bundle:
        bundle.writestr("Regular.ttf", b"regular")
        bundle.writestr("nested/Bold.ttf", b"bold")
    single = tmp_path / "Regular.ttf"
    single.write_bytes(b"regular")
    original = single if kind == "remote-font" else archive
    downloads = []

    def download(url, directory):
        downloads.append(url)
        local = directory / original.name
        local.write_bytes(original.read_bytes())
        return local

    monkeypatch.setattr("fonti.sources._download", download)
    installed = []

    def install(files, *, replace):
        for file in files:
            installed.append(file.read_bytes())
            yield InstallResult(file, file.stem, "installed")

    monkeypatch.setattr("main.install_files", install)
    url = f"https://example.org/{original.name}"
    with closing(Library()) as library:
        view = (
            library.scan(archive)
            if kind == "local-zip"
            else library.open_url({"url": url})
        )
        assert view["source"] == (str(archive) if kind == "local-zip" else url)
        labels = [row["path"] for row in view["fonts"]]
        if kind != "remote-font":
            assert str(Path("nested/Bold.ttf")) in labels
        index = labels.index("Regular.ttf")
        preview = library.fonts[index].path
        original.write_bytes(b"changed after preview")
        broken = tmp_path / "broken.zip"
        broken.write_bytes(b"invalid ZIP")
        with pytest.raises(ValueError, match="broken.zip"):
            library.scan(broken)
        request = {"scanId": view["scanId"], "selected": [index]}
        library.install(request)
        library.install(request)
        assert installed == [b"regular", b"regular"]
        assert downloads == ([] if kind == "local-zip" else [url])
        with ZipFile(broken, "w") as bundle:
            bundle.writestr("Replacement.ttf", b"replacement")
        library.scan(broken)
        next_preview = library.fonts[0].path
        assert next_preview.is_file()
        assert not preview.exists()
        with pytest.raises(ValueError, match="source has changed"):
            library.install(request)
    assert not next_preview.exists()
    assert broken.is_file()


def test_unreadable_collection_in_zip_releases_preview_on_switch(tmp_path):
    archive = tmp_path / "family.zip"
    with ZipFile(archive, "w") as bundle:
        bundle.writestr("Incomplete.ttc", b"ttcf\x00\x01")

    with closing(Library()) as library:
        preview = library.scan(archive)
        assert "Cannot read font metadata" in preview["fonts"][0]["error"]
        extracted = library.fonts[0].path.parent
        library.scan(tmp_path)
        assert not extracted.exists()


@pytest.mark.parametrize(
    "url", ["http://example.org/font.zip", "C:/fonts", "https://", None]
)
def test_url_input_requires_an_https_link(url):
    with pytest.raises(ValueError, match="HTTPS"):
        Library().open_url({"url": url})
