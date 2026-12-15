"""Rebuild all eight labs and run the documentation in both Python UTF-8 modes."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from tools.check_labs import check

ROOT = Path(__file__).resolve().parents[1]


def verify(mode: int, folder: Path) -> None:
    env = dict(os.environ, PYTHONUTF8=str(mode))

    def run(*args, capture=False):
        return subprocess.run(
            [sys.executable, *args],
            cwd=ROOT,
            env=env,
            check=True,
            stdout=subprocess.PIPE if capture else None,
        ).stdout

    version = run("-c", "import sys; print(sys.flags.utf8_mode)", capture=True)
    if int(version) != mode:
        raise ValueError("Python did not accept the requested UTF-8 mode")
    print(f"PYTHONUTF8={mode}", flush=True)
    run("tools/check_docs.py")
    run("-m", "examples.labs", "--output", str(folder))
    check(folder)
    data = b"".join(p.read_bytes() for p in sorted(folder.glob("*.html")))
    if not all(token in data.decode("utf-8") for token in ("π", "ε", "−")):
        raise ValueError("Missing mathematical glyph in the generated collection")
    roots = json.loads(run("-m", "ultracomplexmath", "1", "--roots", "2", "--json", capture=True))
    if roots["count"] != 4 or len(roots["representatives"]) != 4:
        raise ValueError("Invalid root-family JSON")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utf8", type=int, choices=(0, 1))
    args = parser.parse_args()
    for mode in (0, 1) if args.utf8 is None else (args.utf8,):
        with tempfile.TemporaryDirectory(prefix="ucm-labs-") as directory:
            verify(mode, Path(directory))
