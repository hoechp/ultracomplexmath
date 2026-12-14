"""Projective scale freedom and exceptional electromagnetic states."""

import math
from collections import defaultdict
from itertools import product

import pytest

from ultracomplexmath import EPS, ONE, ZERO, DomainError, I, J, MaxwellState, ProjectivePoint, Ultra


@pytest.mark.parametrize("scale", [2.0**-1000, 1e-8, 1, 2.0**1000])
def test_opposite_poles_and_mixed_charts(scale):
    zero = ProjectivePoint(ZERO, scale * ONE)
    infinity = ProjectivePoint(scale * ONE, ZERO)
    assert not zero.equivalent(infinity)
    assert not infinity.equivalent(zero)
    assert zero.equivalent(ProjectivePoint(ZERO, ONE))
    x = 1 + J + EPS * I
    y = 1 - J + EPS * (1 + J)
    point = ProjectivePoint(x, y)
    factor = scale * (2 + J + I + EPS * (3 - 2 * I))
    scaled = ProjectivePoint(x * factor, y * factor)
    # Multiplication by a power of two preserves all the integer coordinates exactly.
    if math.frexp(scale)[0] == 0.5:
        assert point.equivalent(scaled, abs_tol=0, rel_tol=0)
    assert point.equivalent(scaled)
    assert scaled.equivalent(point)
    assert not point.equivalent(ProjectivePoint(x * factor, (y + EPS) * factor))


def test_projective_tolerance_does_not_mix_position_and_velocity():
    a = ProjectivePoint(EPS * 1e250, ONE)
    b = ProjectivePoint(EPS * 1e250 + 1e-5, ONE)
    assert not a.equivalent(b)
    assert a.equivalent(ProjectivePoint(EPS * (1e250 * (1 + 1e-12)), ONE), rel_tol=1e-10)
    with pytest.raises(ValueError):
        a.equivalent(b, rel_tol=math.nan)


def test_all_nonzero_small_integer_null_fields_have_no_rest_observer():
    groups = defaultdict(list)
    for vector in product(range(-5, 6), repeat=3):
        length = sum(x * x for x in vector)
        if length:
            groups[length].append(vector)
    count = 0
    for vectors in groups.values():
        for e, b in product(vectors, repeat=2):
            if sum(x * y for x, y in zip(e, b, strict=True)):
                continue
            with pytest.raises(DomainError, match="null"):
                MaxwellState.from_fields(e, b).energy_rest_boost()
            count += 1
    assert count == 1200


@pytest.mark.parametrize("scale", [2.0**-900, 1, 2.0**900])
def test_nearly_null_remains_timelike_at_any_scale(scale):
    state = MaxwellState.from_fields((scale, scale * 1e-10, 0), (0, 0, scale))
    r = math.asinh(2 * math.hypot(1, 1e-10) / 1e-20) / 2
    assert state.energy_rest_boost()[1] == pytest.approx(r, rel=1e-13)


@pytest.mark.parametrize("rapidity", [1, 25, 500])
def test_oblique_redshift_for_both_real_layers(rapidity):
    state = MaxwellState.from_fields(
        (ZERO, Ultra.dual(3, 6), Ultra.dual(4, 8)), (Ultra.dual(-5, -10), ZERO, ZERO)
    )
    shifted = state.boosted((0, -4, 3), rapidity)
    for e, expected in zip(shifted.electric, (0, 3, 4), strict=True):
        assert e.real == pytest.approx(expected * math.exp(-rapidity), rel=1e-14, abs=0)
        assert e.eps == pytest.approx(2 * expected * math.exp(-rapidity), rel=1e-14, abs=0)
