"""Compare regenerated offline pages to the shipped shell, decisions and numerical data."""

from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

from examples._labs import LABS, ROOT

_DATA = re.compile(r'<script id="[\w-]+" type="application/json">\s*|const DATA\s*=\s*')


def parts(page: str) -> tuple[str, list[object]]:
    """Remove only embedded data, retaining all script logic for an exact comparison."""
    fragments = []
    data = []
    end = 0
    decoder = json.JSONDecoder()
    for match in _DATA.finditer(page):
        if match.start() < end:
            continue
        fragments.append(page[end : match.end()])
        item, end = decoder.raw_decode(page, match.end())
        data.append(item)
    fragments.append(page[end:])
    if not data:
        raise ValueError("Missing embedded lab data")
    return "".join(fragments), data


def compare(actual: object, expected: object, path: str) -> None:
    if isinstance(expected, dict) and isinstance(actual, dict) and expected.keys() == actual.keys():
        for key in expected:
            compare(actual[key], expected[key], f"{path}.{key}")
        return
    if isinstance(expected, list) and isinstance(actual, list) and len(expected) == len(actual):
        for i, (a, e) in enumerate(zip(actual, expected, strict=True)):
            compare(a, e, f"{path}[{i}]")
        return
    if type(actual) is type(expected) and actual == expected:
        return
    if type(actual) in (float, int) and type(expected) in (float, int):
        # The engineering lab rounds to seven significant figures. Detect changes
        # of selection and parameters separately from last-place platform noise.
        rel, floor = (1.1e-6, 2e-14) if path.startswith("impact-lab") else (1e-12, 2e-14)
        if path.endswith(".noiseless"):
            # Subtract two fitted responses and divide by a noise floor near 2e-4.
            floor = 2e-11
        if ".formulas.fd[" in path:
            # Differences subtract binary64 values and divide by twice the step.
            i = int(path.split(".fd[")[1].split("]")[0])
            floor = 5e-15 / 10 ** (-12 + i / 4)
        elif ".max_absolute_errors_Z_" in path:
            floor = 2e-9
        elif ".max_relative_errors_Z_" in path:
            floor = 1e-11
        if math.isclose(actual, expected, abs_tol=floor, rel_tol=rel):
            return
    raise ValueError(f"{path}: {str(actual)[:100]} differs from {str(expected)[:100]}")


def check(folder: Path, reference: Path = ROOT / "docs/gallery") -> None:
    for filename in ["index.html", "assets/focus.svg", *(f"{name}.html" for name in LABS)]:
        path = folder / filename
        if b"\r" in path.read_bytes():
            raise ValueError(f"Expected LF in regenerated {path}")
        generated, shipped = (p.read_text(encoding="utf-8") for p in (path, reference / filename))
        if filename in ("index.html", "assets/focus.svg"):
            if generated != shipped:
                raise ValueError(f"Stale gallery file {filename}")
            continue
        shell, values = parts(generated)
        shipped_shell, shipped_values = parts(shipped)
        if shell != shipped_shell:
            raise ValueError(f"Template or navigation differs in {filename}")
        compare(values, shipped_values, filename)
        print(f"Checked {filename}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="output directory of python -m examples.labs")
    check(parser.parse_args().folder)
