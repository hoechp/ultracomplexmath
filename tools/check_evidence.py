"""Verify the frozen report index and optionally collect a separate set of current results."""

import argparse
import contextlib
import hashlib
import io
import json
import platform
import subprocess
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "docs/evidence/archive.json"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def source_paths(report: dict) -> dict[str, str]:
    # The frontier report predates repository-relative keys.
    return {
        name if "/" in name else f"src/ultracomplexmath/{name}": expected
        for name, expected in report.get("source_sha256", {}).items()
    }


def blobs(specs: set[str]) -> dict[str, str]:
    """Hash canonical Git blobs from a full clone in a single batch."""
    queries = sorted(specs)
    process = subprocess.run(
        ["git", "cat-file", "--batch"],
        input="".join(s + "\n" for s in queries).encode(),
        cwd=ROOT,
        stdout=subprocess.PIPE,
        check=True,
    )
    stream = io.BytesIO(process.stdout)
    result = {}
    for spec in queries:
        header = stream.readline().split()
        if len(header) != 3 or header[1] != b"blob":
            raise ValueError(f"{spec} unavailable. Use --history in a full Git clone.")
        result[spec] = digest(stream.read(int(header[2])))
        if stream.read(1) != b"\n":
            raise ValueError(f"Truncated Git blob at {spec}")
    return result


def check(index: dict, *, history: bool = False) -> dict[str, int]:
    reports = index["reports"]
    paths = {r["record"] for r in reports}
    if index["schema"] != 1 or len(paths) != len(reports):
        raise ValueError("Unexpected archive schema or duplicate report")
    base = index["review_base"]
    queries = set()
    declarations = {}
    changed = 0
    for row in reports:
        record = row["record"]
        data = (ROOT / record).read_bytes().replace(b"\r\n", b"\n")
        if digest(data) != row["sha256"]:
            raise ValueError(f"{record} has changed. Write new reports outside the archive.")
        report = json.loads(data)
        for key in row["environment_keys"] + row["parameter_keys"]:
            if key not in report:
                raise ValueError(f"Unknown key {key} in {record}")
        sources = source_paths(report)
        declarations[record] = sources
        expected = "matched-at-revision" if sources else "no-source-hashes-declared"
        if row["source_status"] != expected or row["source_count"] != len(sources):
            raise ValueError(f"Source metadata disagrees with {record}")
        if not set(row["changed_at_review"]) <= sources.keys():
            raise ValueError(f"Undeclared comparison for {record}")
        changed += len(row["changed_at_review"])
        rev = row["revision"]
        for name in (record, *row["artifacts"], *sources):
            if PurePosixPath(name).is_absolute() or ".." in PurePosixPath(name).parts:
                raise ValueError(f"Expected repository-relative paths for {record}")
            queries.add(f"{rev}:{name}")
        queries.update(f"{base}:{name}" for name in sources)
    if history:
        hashes = blobs(queries)
        for row in reports:
            record = row["record"]
            rev = row["revision"]
            if hashes[f"{rev}:{record}"] != row["sha256"]:
                raise ValueError(f"Wrong revision for {record}")
            differences = []
            for name, declared in declarations[record].items():
                if hashes[f"{rev}:{name}"] != declared:
                    raise ValueError(f"{record} disagrees with {rev}:{name}")
                if hashes[f"{base}:{name}"] != declared:
                    differences.append(name)
            if sorted(differences) != row["changed_at_review"]:
                raise ValueError(f"Incorrect review comparison for {record}")
    return {
        "reports": len(reports),
        "without_source_hashes": sum(not sources for sources in declarations.values()),
        "declared": sum(map(len, declarations.values())),
        "verified_against_git": sum(map(len, declarations.values())) if history else 0,
        "changed_at_review": changed,
    }


def current(*, full: bool = False) -> dict:
    import ultracomplexmath as u
    from tools import (
        frontier_probe,
        geometric_structure_probe,
        loop_probe,
        novelty_probe,
        research_probe,
    )

    if not __debug__:
        raise RuntimeError("Run without -O to retain probe assertions")
    if not Path(u.__file__).resolve().is_relative_to(ROOT / "src"):
        raise ValueError("The current probes require this checkout's editable install")
    results = {}
    for key, module in (
        ("research", research_probe),
        ("frontier", frontier_probe),
        ("geometry", geometric_structure_probe),
    ):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            module.main()
        results[key] = json.loads(output.getvalue())
    results["focus"] = loop_probe.check()
    results["novelty"] = novelty_probe.report(full)
    files = sorted(
        p
        for folder in ("src/ultracomplexmath", "tools", "examples", "tests")
        for p in (ROOT / folder).rglob("*")
        if p.suffix in {".py", ".html", ".js", ".css"}
    )
    return {
        "schema": 1,
        "scope": "Current checkout, five bounded probes. No historical figure regeneration.",
        "environment": {
            "python": platform.python_version(),
            "system": platform.system(),
            "ultracomplexmath": u.__version__,
        },
        "parameters": {"full_novelty_grid": full},
        "source_sha256": {
            path.relative_to(ROOT).as_posix(): digest(path.read_bytes().replace(b"\r\n", b"\n"))
            for path in files
        },
        "results": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--history", action="store_true", help="Verify original Git blobs in a full clone"
    )
    parser.add_argument(
        "--current", type=Path, help="Write current results, e.g. build/current.json"
    )
    parser.add_argument(
        "--full", action="store_true", help="Use the full novelty grid with --current"
    )
    args = parser.parse_args()
    if args.full and not args.current:
        parser.error("--full needs --current")
    index = json.loads(ARCHIVE.read_text(encoding="utf-8"))
    print(json.dumps(check(index, history=args.history), indent=2))
    if args.current:
        if args.current.resolve().is_relative_to(ROOT / "docs"):
            parser.error("Choose a destination outside the documentation archive")
        data = json.dumps(current(full=args.full), allow_nan=False, indent=2) + "\n"
        args.current.parent.mkdir(parents=True, exist_ok=True)
        args.current.write_text(data, encoding="utf-8", newline="\n")
        print(f"Wrote {args.current}")


if __name__ == "__main__":
    main()
