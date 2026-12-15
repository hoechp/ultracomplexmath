"""Check the three pip inputs against uv.lock. Use uv 0.13.15 to regenerate."""

from __future__ import annotations

import argparse
import difflib
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="replace the three requirements lists")
    args = parser.parse_args()
    subprocess.run(["uv", "lock", "--check"], cwd=ROOT, check=True)
    stale = False
    for extra in ("dev", "plot", "arrays"):
        file = ROOT / f"requirements-{extra}.lock"
        content = subprocess.check_output(
            [
                "uv",
                "export",
                "--locked",
                "--extra",
                extra,
                "--no-emit-project",
                "--no-hashes",
                "--no-header",
                "--no-annotate",
            ],
            cwd=ROOT,
            encoding="utf-8",
        )
        if args.write:
            file.write_text(content, encoding="utf-8", newline="\n")
        before = file.read_text(encoding="utf-8")
        if before != content:
            stale = True
            print(
                "".join(
                    difflib.unified_diff(
                        before.splitlines(True),
                        content.splitlines(True),
                        file.name,
                        f"uv export --extra {extra}",
                    )
                )
            )
    if stale:
        raise SystemExit("Run python tools/check_locks.py --write and inspect the diff.")
    print("All three pip inputs match uv.lock.")


if __name__ == "__main__":
    main()
