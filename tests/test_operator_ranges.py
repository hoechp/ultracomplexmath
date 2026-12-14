"""Scale, representability and resolved phases of projective and linear maps."""

import cmath
import math

import pytest

from ultracomplexmath import (
    EPS,
    ONE,
    ZERO,
    I,
    J,
    Mobius,
    ModeOperator,
    NonFiniteError,
    NonInvertibleError,
    ProjectivePoint,
    Ultra,
)


@pytest.mark.parametrize("scale", [1e-300, 1e-200, 1.0, 1e200, 1e300])
def test_mobius_identity_scale_and_charts(scale):
    v = Ultra(scale)
    op = Mobius(v, ZERO, ZERO, v)
    assert op(I) == I
    assert (op.inverse() @ op)(J + EPS) == J + EPS
    for p in (
        ProjectivePoint(v, ZERO),
        ProjectivePoint(ZERO, v),
        ProjectivePoint(v * (1 + J), v * (1 - J)),
    ):
        assert op.apply_projective(p).equivalent(p)
    with pytest.raises(NonInvertibleError):
        Mobius(v * (1 + J), ZERO, ZERO, v)
    with pytest.raises(NonInvertibleError):
        Mobius(v, v, v, v + EPS)


def test_determinant_range_does_not_decide_invertibility():
    v = Ultra(1e200)
    op = Mobius(v, ZERO, ZERO, v)
    with pytest.raises(NonFiniteError):
        op.determinant()
    assert op(ONE) == ONE


@pytest.mark.parametrize("tiny", [Ultra(1e-20), EPS * 1e-20, I * 1e-20])
def test_converting_to_two_halves_reports_a_lost_signal(tiny):
    with pytest.raises(NonFiniteError, match="component"):
        ModeOperator.from_matrix(1 + I + EPS, ZERO, ZERO, tiny)


def test_flow_matrix_holds_separate_decay_rates():
    g = ModeOperator.from_matrix(-40 * ONE + EPS, ZERO, ZERO, ZERO)
    (a, b), (c, d) = g.flow_matrix()
    assert (a.real, a.eps) == pytest.approx((math.exp(-40),) * 2, abs=0, rel=1e-14)
    assert a * d - b * c == a
    assert d == ONE and b == c == ZERO
    with pytest.raises(NonFiniteError, match="flow_matrix"):
        g.flow()


@pytest.mark.parametrize("frequency", [1e16, 1e18, 2.0**54])
def test_large_scalar_and_two_mode_rotations(frequency):
    g = ModeOperator((frequency + EPS) * I, ZERO)
    result = g.flow()
    phase = cmath.exp(1j * frequency)
    assert result.alpha.isclose(Ultra.coerce(phase) * (1 + I * EPS), abs_tol=1e-14)
    omega = frequency + EPS
    h = ModeOperator.from_matrix(ZERO, omega, -omega, ZERO)
    (a, b), (c, d) = h.flow().matrix()
    assert a == d and b == -c
    assert (a.real, b.real) == pytest.approx((phase.real, phase.imag), abs=1e-14)
    assert (a.eps, b.eps) == pytest.approx((-phase.imag, phase.real), abs=1e-14)
    assert (a * d - b * c).isclose(ONE, rel_tol=1e-14, abs_tol=1e-14)
