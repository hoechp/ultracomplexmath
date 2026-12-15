"""The implemented column of the roadmap must resolve to real objects and tests."""

import ast
import re
from importlib import import_module
from pathlib import Path

from tools.imports import ROOT


def resolve(entry):
    names = entry.split(".")
    if names[0] == "examples":
        obj = import_module(".".join(names[:2]))
        names = names[2:]
    elif names[0] == "modular":
        obj = import_module("ultracomplexmath.modular")
        names = names[1:]
    else:
        obj = import_module("ultracomplexmath")
    for name in names:
        obj = getattr(obj, name)
    return obj


def test_roadmap_status():
    page = ROOT / "docs/research/roadmap.md"
    lines = page.read_text(encoding="utf-8").splitlines()
    rows = [line.strip("| ").split(" | ") for line in lines if line.startswith("| G")]
    assert [row[0] for row in rows] == [f"G{i:02}" for i in range(1, 20)]
    for key, scope, entries, evidence, next_step in rows:
        assert re.match(r"(Core|Probe|Example) \d+\.\d+\.\d+", scope), key
        assert entries and next_step
        for name in entries.split(", "):
            assert name.startswith("`") and name.endswith("`"), key
            assert resolve(name.strip("`")) is not None
        for link in re.split(r"(?<=\)) and (?=\[)", evidence):
            match = re.fullmatch(r"\[[^\]]+\]\((\.\./\.\./tests/test_\w+\.py)\)", link)
            assert match, key
            test = Path(page.parent, match[1])
            tree = ast.parse(test.read_text(encoding="utf-8"))
            assert any(
                isinstance(n, ast.FunctionDef) and n.name.startswith("test_")
                for n in ast.walk(tree)
            ), key
