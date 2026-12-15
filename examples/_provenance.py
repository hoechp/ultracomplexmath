"""Capture the sources and actual environment behind a new gallery rendering."""

import hashlib
import platform
from importlib.metadata import version
from pathlib import Path

import ultracomplexmath as u

ROOT = Path(__file__).resolve().parents[1]


def provenance(*, quick: bool, selection: str) -> dict:
    """Fingerprint the package, example models, references, templates and renderers."""
    sources = {}
    here = Path(u.__file__).resolve().parent
    for folder, prefix in ((here, "src/ultracomplexmath"), (ROOT / "examples", "examples")):
        for path in sorted(folder.rglob("*")):
            if path.suffix in {".py", ".html", ".js", ".css"}:
                key = f"{prefix}/{path.relative_to(folder).as_posix()}"
                sources[key] = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    return {
        "environment": {
            "python": platform.python_version(),
            "system": platform.system(),
            "ultracomplexmath": u.__version__,
            **{name: version(name) for name in ("numpy", "matplotlib", "pillow")},
        },
        "selection": selection,
        "quick": quick,
        "source_sha256": sources,
    }
