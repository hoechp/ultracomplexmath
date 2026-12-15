"""Reference cases for metric degeneracy, small angles and translated linkages."""

import math

import pytest

from ultracomplexmath import (
    Binary,
    DomainError,
    Dual,
    Joint,
    Mechanism,
    geometry as g,
    metric_project,
)
from ultracomplexmath._vectors import project, unit


def test_vector_exports_are_compatible():
    assert g.project is project and g.unit is unit
    with pytest.raises(DomainError):
        unit((0, 0, 0))


@pytest.mark.parametrize("scale", [1e-300, 1e-170, 1e-20, 1, 1e170, 1e300])
def test_dual_direction_retains_the_body(scale):
    v = Dual(scale, 1)
    assert metric_project(v, v) == v
    assert metric_project(Dual(scale, 2), v) == v
    b = Binary(scale, math.nextafter(scale, 0))
    assert metric_project(b, b) == b
    for null in (Dual(0, scale), Binary(scale, scale)):
        with pytest.raises(DomainError):
            metric_project(null, null)


@pytest.mark.parametrize("slope", [1e-3, 1e-5, 1e-7, 1e-9])
def test_almost_parallel_lines(slope):
    a = g.Line((-2, 0, 0), (1, 0, 0))
    for offset in (0, -3, 7):
        b = g.Line((1 + offset, slope * offset, 0), (1, slope, 0))
        for first, second in ((a, b), (b, a)):
            assert first.intersection(second) == pytest.approx((1, 0, 0), abs=1e-14)
        skew = g.Line(g.add(b.point, (0, 0, 0.1)), b.direction)
        assert skew.connecting_normal(a) == pytest.approx((0, 0, -0.1), abs=1e-14)
        with pytest.raises(DomainError):
            skew.intersection(a)
    with pytest.raises(DomainError):
        a.intersection(g.Line((1, 0, 0), (1, slope, 0)), angular_tolerance=0.01)


@pytest.mark.parametrize("distance", [1.0, 1e-14, 1e-15, 1e-300])
@pytest.mark.parametrize("origin", [(0.0, 0.0, 0.0), (1e20, -1e20, 1e20)])
def test_child_orientation_independent_of_length_and_origin(distance, origin):
    for sign in (-1, 1):
        parent = Mechanism(
            Joint(position=origin, length=sign * distance, angle=Binary(-math.pi / 2))
        )
        child = Mechanism(Joint(), parent)
        assert child.adjusted_joint.displacement_axis == pytest.approx((0, -sign, 0), abs=1e-14)


def test_zero_length_and_opposite_axes():
    zero = Mechanism(Joint(length=0, angle=Binary(math.pi / 2)))
    assert Mechanism(Joint(), zero).adjusted_joint.endpoint == pytest.approx((1, 0, 0))
    reversed_parent = Mechanism(Joint(length=-1))
    assert Mechanism(Joint(), reversed_parent).adjusted_joint.endpoint == pytest.approx((-2, 0, 0))
