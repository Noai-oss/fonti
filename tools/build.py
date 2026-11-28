"""Build Fonti's standalone Windows x64 executables."""

import argparse
import hashlib
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
DESKTOP = ROOT / "desktop"
TAG = "v3.0.0-beta.6"
ASSET = f"JadeView_win_x64_{TAG}.26K02.zip"
RELEASE = f"https://github.com/JadeViewDocs/JadeView/releases/download/{TAG}/{ASSET}"
SHA256 = "2402d7523617fabb085e7186dc5ac36f42cf691c178531c9cb7e71d25b0679a8"
DLL = "JadeView_x64.dll"


def prepare_runtime(stage: Path, archive: Path | None) -> None:
    if archive is None:
        archive = stage / ASSET
        with urlopen(RELEASE, timeout=60) as response, archive.open("wb") as out:
            shutil.copyfileobj(response, out)
    with archive.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA256:
            raise SystemExit(f"SHA-256 mismatch for {archive}. Expected {SHA256}.")
        with ZipFile(stream) as sdk:
            sdk.extract(DLL, stage)
            sdk.extract("README.txt", stage / "JadeView")


def build(target: str, sdk_zip: Path | None) -> None:
    stage = ROOT / "build" / target
    stage.mkdir(parents=True, exist_ok=True)
    if target == "gui":
        prepare_runtime(stage, sdk_zip)
        entry = DESKTOP / "main.py"
        options = [
            "--name=Fonti",
            "--windowed",
            f"--add-binary={stage / DLL}:.",
            f"--add-data={DESKTOP / 'ui'}:ui",
            f"--add-data={stage / 'JadeView'}:notices/JadeView",
        ]
    else:
        entry = ROOT / "src" / "fonti" / "__main__.py"
        options = ["--name=fonti-cli", "--console", "--recursive-copy-metadata=typer"]

    subprocess.run(
        [
            sys.executable,
            "-m",
            "PyInstaller",
            "--onefile",
            "--noupx",
            f"--specpath={stage}",
            f"--workpath={stage / 'pyi'}",
            f"--distpath={ROOT / 'dist'}",
            f"--paths={ROOT / 'src'}",
            "--hidden-import=fontTools.ttLib.tables._n_a_m_e",
            "--copy-metadata=fonttools",  # Includes the FontTools license files.
            f"--add-data={Path(sys.base_prefix) / 'LICENSE.txt'}:notices/Python",
            *options,
            str(entry),
        ],
        check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "target", nargs="?", choices=("cli", "gui"), help="default: both"
    )
    parser.add_argument(
        "--sdk-zip", type=Path, help="use a local JadeView release ZIP for the GUI"
    )
    args = parser.parse_args()
    if sysconfig.get_platform() != "win-amd64":
        parser.error("use x64 Python on Windows to build the executables")
    targets = (args.target,) if args.target else ("cli", "gui")
    for target in targets:
        build(target, args.sdk_zip)


if __name__ == "__main__":
    main()
