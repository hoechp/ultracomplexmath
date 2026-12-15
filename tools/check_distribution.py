"""Verify wheel boundaries and the files needed to rebuild the labs from an sdist."""

import argparse
import tarfile
import zipfile
from email.parser import BytesParser
from pathlib import Path, PurePosixPath

from ultracomplexmath import __version__

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "ultracomplexmath"


def expected():
    patterns = {
        "docs": {".md", ".html", ".json", ".svg", ".zip", ".gif", ".png"},
        "examples": {".py", ".js", ".css", ".html"},
        "tests": {".py", ".json"},
        "tools": {".py"},
        "src/ultracomplexmath": {".py", ".typed"},
    }
    for folder, suffixes in patterns.items():
        for path in (ROOT / folder).rglob("*"):
            if path.suffix in suffixes:
                yield path.relative_to(ROOT).as_posix()
    yield from (
        "LICENSE",
        "README.md",
        "CHANGELOG.md",
        "CONTRIBUTING.md",
        "pyproject.toml",
        "uv.lock",
    )
    for group in ("dev", "arrays", "plot"):
        yield f"requirements-{group}.lock"


def check(dist: Path) -> None:
    name = f"{PACKAGE}-{__version__}"
    sources = set(expected())
    with tarfile.open(dist / f"{name}.tar.gz", "r:gz") as archive:
        for path in sorted(sources):
            file = archive.extractfile(f"{name}/{path}")
            if file is None or file.read() != (ROOT / path).read_bytes():
                raise ValueError(f"Source mismatch for {path}")
    with zipfile.ZipFile(dist / f"{name}-py3-none-any.whl") as archive:
        modules = {
            p for p in archive.namelist() if PurePosixPath(p).parts[0] != f"{name}.dist-info"
        }
        expected_code = {p[len("src/") :] for p in sources if p.startswith("src/")}
        if modules != expected_code:
            raise ValueError(f"Unexpected wheel boundary: {modules ^ expected_code}")
        for module in modules:
            if archive.read(module) != (ROOT / "src" / module).read_bytes():
                raise ValueError(f"Wheel mismatch for {module}")
        metadata = BytesParser().parsebytes(archive.read(f"{name}.dist-info/METADATA"))
        if metadata["Version"] != __version__ or metadata["Name"] != PACKAGE:
            raise ValueError("Inconsistent project metadata")
        for requirement in metadata.get_all("Requires-Dist", []):
            if "extra ==" not in requirement:
                raise ValueError(f"Unexpected runtime dependency {requirement}")
    print(f"Checked {len(sources)} source files and {len(modules)} wheel files for {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dist", nargs="?", type=Path, default=ROOT / "dist")
    check(parser.parse_args().dist)
