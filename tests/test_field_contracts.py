"""Resolved coordinates, independent Maxwell tolerances and bounded sampling."""

import math

import pytest

from ultracomplexmath import (
    EPS,
    ONE,
    CoordinateSpace,
    ExactUltra,
    I,
    Ultra,
    UltraField,
    exact_hopfion,
    hopfion,
    periodic_maxwell_field,
)


@pytest.mark.parametrize("name", ["π", "ε", "î", "Ê", "ê", "𝑖", "self", "e", "pπ"])
def test_axis_names_have_the_same_meaning_in_formulas_and_point_updates(name):
    with pytest.raises(ValueError):
        CoordinateSpace((name,), None)
    with pytest.raises(ValueError):
        UltraField.from_formula("x", parameters={name: 5})


@pytest.mark.parametrize("center", [0.0, 1e11, 1e12])
def test_derivatives_use_realized_coordinates_once(center):
    calls = []

    def field(p):
        x = p["x"] - center
        calls.append(x)
        return x * (ONE + I * EPS) + x * x * (2 + EPS)

    space = CoordinateSpace(("x",), None)
    f = UltraField(field, space)
    assert f.partial("x").at(center).value.isclose(ONE + I * EPS, abs_tol=1e-12)
    calls.clear()
    assert f.partial("x", order=2).at(center).value.isclose(4 + 2 * EPS, abs_tol=1e-9)
    assert len(calls) == len(set(calls)) == 5
    assert UltraField.from_formula("x", space=space).partial("x").at(
        center
    ).value.real == pytest.approx(1, rel=1e-13)


def test_sampling_checks_size_before_touching_any_coordinates():
    class TooLarge:
        def __len__(self):
            return 10**9

        def __getitem__(self, index):
            pytest.fail("over-budget axis was copied")

    field = UltraField.constant(ONE, CoordinateSpace(("x",), None))
    with pytest.raises(ValueError, match="max_points"):
        field.sample({"x": TooLarge()}, max_points=1000)


@pytest.mark.parametrize("x", [2.0**35, 2.0**172, 1e52, 1e77, 1e90])
def test_far_field_and_tangents_stay_available(x):
    v = Ultra.dual(x, x / 4)
    reference = exact_hopfion(ExactUltra.from_approximate(v), 0, 0)
    actual = hopfion(v, 0, 0).components
    for z, q in zip(actual, reference, strict=True):
        assert z == q.approximate()


@pytest.mark.parametrize("slot", range(4))
def test_fourier_cutoff_is_independent_of_longitudinal_content(slot):
    np = pytest.importorskip("numpy")
    layers = [np.zeros((7, 1, 1, 3)) for _ in range(4)]
    samples = np.cos(np.arange(7) * math.tau / 7)

    def fit(**kwargs):
        return periodic_maxwell_field(
            *layers[:2],
            (math.tau,) * 3,
            electric_tangent=layers[2],
            magnetic_tangent=layers[3],
            atol=1.0,
            **kwargs,
        )

    layers[slot][:, 0, 0, 0] = 5 * samples
    with pytest.raises(ValueError, match="divergence"):
        fit()
    layers[slot][:, 0, 0, 0] = 0
    for amp in (0.75, 1.5):
        layers[slot][:, 0, 0, 1] = amp * samples
        layers[slot][:, 0, 0, 2] = amp
        state = fit().at(0, 0, 0)
        layer = (state.electric, state.magnetic)[slot % 2]
        for component in layer[1:]:
            x = component.eps if slot >= 2 else component.real
            assert x == pytest.approx(0.0 if amp < 1 else amp, abs=1e-14)
