"""Record relative and absolute library imports without importing the package."""

from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "ultracomplexmath"
SOURCE = ROOT / "src" / PACKAGE
GRAPH = ROOT / "docs/architecture/imports.json"
API = ROOT / "tests/fixtures/public-api.json"


def dependencies(node: ast.AST) -> set[str]:
    if isinstance(node, ast.ImportFrom):
        if node.level or node.module == PACKAGE:
            return {node.module} if node.level and node.module else {a.name for a in node.names}
        if node.module and node.module.startswith(PACKAGE + "."):
            return {node.module.removeprefix(PACKAGE + ".")}
    if isinstance(node, ast.Import):
        return {
            "__init__" if a.name == PACKAGE else a.name.removeprefix(PACKAGE + ".")
            for a in node.names
            if a.name == PACKAGE or a.name.startswith(PACKAGE + ".")
        }
    return set()


def graph() -> dict[str, dict[str, list[str]]]:
    result = {}
    for file in sorted(SOURCE.glob("*.py")):
        tree = ast.parse(file.read_text(encoding="utf-8"))
        top = {dep for node in tree.body for dep in dependencies(node)}
        all_deps = {dep for node in ast.walk(tree) for dep in dependencies(node)}
        result[file.stem] = {
            "imports": sorted(top),
            "deferred_or_type_only": sorted(all_deps - top),
        }
    return result


def exports() -> dict[str, list[str]]:
    tree = ast.parse((SOURCE / "__init__.py").read_text(encoding="utf-8"))
    return {
        node.module: sorted(a.name for a in node.names)
        for node in tree.body
        if isinstance(node, ast.ImportFrom) and node.level and node.module
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="refresh contracts for review")
    args = parser.parse_args()
    for path, data in ((GRAPH, graph()), (API, exports())):
        if args.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                json.dumps(data, sort_keys=True, indent=2) + "\n", encoding="utf-8", newline="\n"
            )
        if json.loads(path.read_text(encoding="utf-8")) != data:
            raise SystemExit(f"Review changes to {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
