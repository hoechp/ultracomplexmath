import math
from types import SimpleNamespace

import pytest

from ultracomplexmath import EPS, ONE, ExpressionError, I, J, Ultra
from ultracomplexmath.numbers import Binary, Dual
from ultracomplexmath.visuals import domain_color_grid, sample_curve


def test_curve_samples_and_domain_failures():
    curve = sample_curve("f=exp(x*i); y=2", 0, math.tau, 5)
    assert curve.component(0) == pytest.approx((1, 0, -1, 0, 1), abs=1e-12)
    assert curve.component(2) == pytest.approx((0, 1, 0, -1, 0), abs=1e-12)
    assert sample_curve("1/x", -1, 1, 3).values == (Ultra(-1), None, Ultra(1))
    with pytest.raises(ExpressionError):
        sample_curve("sin(missing)")
    for source in ("f=y;y=f", "f=x+missing"):
        with pytest.raises(ExpressionError):
            sample_curve(source)


@pytest.mark.parametrize("kind", [Binary, Dual])
def test_domain_sampling(kind):
    grid = domain_color_grid("x*x", kind=kind, resolution=5)
    for y, row in zip(grid.ys, grid.values, strict=True):
        for x, value in zip(grid.xs, row, strict=True):
            assert value.isclose(kind(x, y) ** 2)
    assert all(0 <= c <= 1 for row in grid.colors for pixel in row for c in pixel)


def test_graphical_controls(tmp_path):
    mpl = pytest.importorskip("matplotlib")
    mpl.use("Agg")
    import matplotlib.pyplot as plt

    from ultracomplexmath.gui import FormulaExplorer, MechanismExplorer

    formula = FormulaExplorer()
    formula.range.set_val("-1, 1, 9")
    formula.phase.set_val(0.5)
    for i in range(4):
        formula.mode.set_active(i)
        assert formula.status.get_color() != "#ad2323"
    marker = formula.marker
    formula.on_key(SimpleNamespace(key="right", inaxes=formula.axes))
    assert formula.marker == marker + 0.1
    formula.on_click(SimpleNamespace(inaxes=formula.axes, xdata=0.2, ydata=0.1))
    assert formula.marker == 0.2 + 0.1j
    formula.formula.set_val("missing(x)")
    assert formula.status.get_color() == "#ad2323"
    formula.formula.set_val("exp((x+t)*i)")
    formula.mode.set_active(0)
    formula.figure.savefig(tmp_path / "formula.png")
    mechanism = MechanismExplorer()
    mechanism.sliders[0].set_val(0.75)
    end = mechanism.machine.mechanisms["elbow"].adjusted_joint.endpoint
    assert end == pytest.approx((0, 3.5, 0), abs=1e-12)
    mechanism.figure.savefig(tmp_path / "mechanism.png")
    for name in ("formula", "mechanism"):
        assert (tmp_path / f"{name}.png").stat().st_size > 1000
    plt.close("all")


def test_domain_projection_and_contours():
    grid = domain_color_grid(
        "x*x", resolution=5, input_basis=(I + J, EPS), components=(0, 6), contours=(8, 1, 0)
    )
    assert len(grid.values) == 5
    assert grid.values[0][0].imag == pytest.approx(8)
    assert grid.colors[2][2] == (0, 0, 0)
    projected_norm = domain_color_grid(
        "x", resolution=3, input_basis=(ONE, EPS), components=(None, 4)
    )
    assert projected_norm.values[0][0].real == pytest.approx(math.sqrt(8))


@pytest.mark.parametrize("formula", ["x=j", "x=2*x", "t=x"])
def test_plot_target_is_not_a_runtime_parameter(formula):
    with pytest.raises(ExpressionError):
        sample_curve(formula, count=3, parameters={"t": 1})
    with pytest.raises(ExpressionError):
        domain_color_grid(formula, resolution=3, parameters={"t": 1})
    assert sample_curve("f=x*k;k=2", 1, 3, 3, parameters={"k": 4}).values == (
        Ultra(4),
        Ultra(8),
        Ultra(12),
    )


def test_grid_distinguishes_invalid_results_and_supports_component_pairs():
    g = domain_color_grid("j*x", resolution=5)
    assert g.outside_plane == 24 and not g.domain_errors
    assert domain_color_grid("1/x", resolution=5).domain_errors == 1
    assert domain_color_grid("exp(1000*x)", resolution=3).overflows == 3
    assert domain_color_grid("j*x", resolution=5, components=(1, 3)).undefined_count == 0


def test_axis_supports_wide_ranges_and_diagnoses_repeated_points():
    from ultracomplexmath.visuals import linspace

    for start in [-1e308, 0]:
        points = linspace(start, 1e308, 5)
        assert all(map(math.isfinite, points)) and points[0] == start and points[-1] == 1e308
        assert tuple(sorted(set(points))) == points
    with pytest.raises(ValueError, match="step"):
        linspace(1, math.nextafter(1, 2), 3)


def test_pole_at_marker_still_draws_labeled_map():
    pytest.importorskip("matplotlib").use("Agg")
    import matplotlib.pyplot as plt

    from ultracomplexmath.gui import FormulaExplorer

    explorer = FormulaExplorer("1/x", "vectors")
    try:
        assert explorer.axes.get_title() and explorer.axes.get_ylabel() == "i"
        assert not explorer.error and "undefined at marker" in explorer.status.get_text()
        explorer.range.set_val("-1,1,7")
        explorer.formula.set_val("cos(x)")
        explorer.mode.set_active(4)
        assert all(panel.get_visible() for panel in explorer.panels)
        assert not explorer.error and "0 undefined" in explorer.status.get_text()
    finally:
        plt.close(explorer.figure)


def test_failed_export_preserves_an_existing_file(tmp_path):
    import subprocess
    import sys

    pytest.importorskip("matplotlib")
    out = tmp_path / "previous.png"
    out.write_bytes(b"keep")
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "ultracomplexmath.gui",
            "--view",
            "domain",
            "--formula",
            "missing(x)",
            "--output",
            str(out),
        ],
        capture_output=True,
        check=False,
    )
    assert result.returncode == 2 and b"missing" in result.stderr and out.read_bytes() == b"keep"
