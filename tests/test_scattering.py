"""Independent power balances use the raw amplitudes on both sides of the stack."""

import math

import pytest

from examples.impact_models import coating_response
from examples.scattering import coating_scattering
from tools.scattering_probe import PAIR
from ultracomplexmath import ONE, ZERO


@pytest.mark.parametrize("pol,index", [("s", 0), ("p", 1)])
@pytest.mark.parametrize("angle", [0, 27, 70])
def test_scattering_and_reciprocity(pol, index, angle):
    result = coating_scattering(530, angle, polarization=pol, scales=(1.03, 1))
    short = coating_response(530, angle, scale=1.03)
    a = result.amplitudes
    for actual, expected in (
        (a.reflection, short.reflection),
        (a.transmission, short.transmission),
    ):
        assert actual.channels()[0] == pytest.approx(expected.channels()[index], abs=3e-14)
    ratio = result.exit / result.entrance
    assert a.reverse_transmission.isclose(ratio * a.transmission, abs_tol=3e-14, rel_tol=0)
    assert (a.reflection.abs2() + ratio * a.transmission.abs2()).isclose(
        ONE, abs_tol=5e-14, rel_tol=0
    )
    assert (a.reverse_reflection.abs2() + a.reverse_transmission.abs2() / ratio).isclose(
        ONE, abs_tol=5e-14, rel_tol=0
    )
    # Lossless scattering also preserves interference between the input ports.
    cross = (
        a.reflection.conjugate("i") * a.reverse_transmission
        + ratio * a.transmission.conjugate("i") * a.reverse_reflection
    )
    assert cross.isclose(ZERO, abs_tol=5e-14)


@pytest.mark.parametrize("polarization", ["s", "p"])
def test_resolve_weak_power_and_derivative(polarization):
    result = coating_scattering(530, polarization=polarization, layers=PAIR * 25)
    # Independent 90-decimal matrix product in tools/scattering_probe.py.
    assert result.transmittance.real == pytest.approx(2.84708591913655e-18, rel=1e-13, abs=0)
    assert result.transmittance.eps == pytest.approx(-1.04012075737172e-18, rel=1e-13, abs=0)
    assert result.reflectance.eps == -result.transmittance.eps
    assert result.reflectance.real == 1
    assert 1 - result.reflectance.real != result.transmittance.real


def test_empty_stack_and_seed_direction():
    bare = coating_scattering(550, layers=())
    assert bare.reflectance.real == pytest.approx((0.52 / 2.52) ** 2)
    assert bare.reflectance.tangent == ZERO
    first = coating_scattering(700, 60)
    second = coating_scattering(700, 60, direction=(0, 1))
    both = coating_scattering(700, 60, direction=(1, -2))
    assert both.reflectance.eps == pytest.approx(
        first.reflectance.eps - 2 * second.reflectance.eps, abs=2e-15
    )


@pytest.mark.parametrize(
    "kw",
    [
        {"scales": (1,)},
        {"scales": (1, -2)},
        {"direction": (1, math.inf)},
        {"polarization": "x"},
        {"direction": ()},
    ],
)
def test_invalid_inputs(kw):
    with pytest.raises(ValueError):
        coating_scattering(550, **kw)
