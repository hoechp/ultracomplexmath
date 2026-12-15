"""Real-linear first variations need their own checks after a projection."""

import math

import pytest

from ultracomplexmath import EPS, I, Ultra, periodic_maxwell_field


def test_complex_conjugation_and_squared_amplitude_have_real_linear_differentials():
    z = Ultra.from_channels((2 + 3j, 0), (-1 + 4j, 0))
    u = Ultra.from_channels((-2 + 1j, 0), (2 - 5j, 0))
    v = Ultra.from_channels((3j, 0), (1j, 0))
    for f in (lambda w: w.conjugate("i"), lambda w: w.abs2()):

        def variation(direction, transform=f):
            return transform(z + EPS * direction).tangent

        assert variation(2 * u - 3 * v) == 2 * variation(u) - 3 * variation(v)
        assert variation(I * u) != I * variation(u)
    for (a, da), (b, db) in zip(
        (z + EPS * u).channels(), (z + EPS * u).abs2().channels(), strict=True
    ):
        assert b == a.real**2 + a.imag**2
        assert db == 2 * (a.conjugate() * da).real
    assert (z + EPS * u).conjugate("i").tangent == u.conjugate("i")


def test_two_real_fourier_quadratures_propagate_different_directions():
    np = pytest.importorskip("numpy")
    x = np.arange(9) * math.tau / 9
    zero = np.zeros((9, 1, 1, 3))

    def samples(c, s):
        values = zero.copy()
        values[:, 0, 0, 1] = c * np.cos(x) + s * np.sin(x)
        return values

    # A purely real initial field requires a conjugate Fourier partner.
    # Both tangent directions should survive projection and time evolution.
    for c, s in [(1, 0), (0, 1), (2, -3)]:
        field = periodic_maxwell_field(
            samples(1, 0), zero, (math.tau,) * 3, electric_tangent=samples(c, s)
        )
        for point, time in [(0.23, 0.0), (-0.41, 0.74), (1.2, -2.1)]:
            v = field.at(point, 0, 0, time=time).electric[1]
            assert v.real == pytest.approx(math.cos(point) * math.cos(time), abs=2e-15)
            assert v.eps == pytest.approx(
                (c * math.cos(point) + s * math.sin(point)) * math.cos(time), abs=4e-15
            )
