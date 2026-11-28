"""Build only the GUI through the shared Windows build script."""

import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    script = Path(__file__).resolve().parents[1] / "tools" / "build.py"
    sys.exit(subprocess.call([sys.executable, script, "gui", *sys.argv[1:]]))
