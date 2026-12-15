"""Verify the installed wheel outside the checkout, optionally in a core-only environment."""

import argparse
import importlib
import importlib.metadata
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OPTIONAL = ("numpy", "xarray", "matplotlib", "PIL")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core-only", action="store_true")
    args = parser.parse_args()
    import ultracomplexmath as u

    file = Path(u.__file__).resolve()
    assert not file.is_relative_to(ROOT / "src"), f"Imported checkout at {file}"
    assert file.with_name("py.typed").is_file()
    assert u.__version__ == importlib.metadata.version("ultracomplexmath")
    manifest = json.loads((ROOT / "tests/fixtures/public-api.json").read_text(encoding="utf-8"))
    names = []
    for module, public in manifest.items():
        owner = importlib.import_module(f"ultracomplexmath.{module}")
        for name in public:
            assert getattr(u, name) is getattr(owner, name), name
            names.append(name)
    assert sorted(names) == sorted(u.__all__)
    assert u.I * u.I == -u.ONE and u.J * u.J == u.ONE and u.EPS * u.EPS == u.ZERO
    assert u.evaluate_exact("(1+j)*(1-j)") == u.QZERO
    assert u.UltraField.from_formula("x+eps*t").slice(z=0, t=1).at(2, 3).value.eps == 1
    assert u.torus().area_density(u.torus().space.point(0, 0)) > 0
    assert not set(OPTIONAL).intersection(sys.modules)
    if args.core_only:
        for name in OPTIONAL:
            assert importlib.util.find_spec(name) is None, name
    else:
        import matplotlib
        import numpy as np
        import xarray as xr

        assert np.isfinite(np.array(u.I.coefficients)).all()
        assert xr.DataArray(np.array(u.J.coefficients)).size == 8
        assert matplotlib.__version__
    print(
        f"ultracomplexmath {u.__version__}: {len(names)} exports, type marker and core checks passed"
    )


if __name__ == "__main__":
    main()
