"""Independent, coefficient-scaled checks on finite arithmetic."""

import math
from decimal import Decimal, localcontext
from itertools import product

import pytest

from ultracomplexmath import (
    EPS,
    ONE,
    QI,
    ZERO,
    Binary,
    Complex,
    Dual,
    ExactUltra,
    I,
    J,
    NonFiniteError,
    Polar2D,
    Ultra,
)
from ultracomplexmath.modular import ModularRing, Residue
from ultracomplexmath.number_theory import BigInt


@pytest.mark.parametrize("h", [1e-10, 1e-20, 1e-100, 1e-300])
def test_split_coefficients_on_the_same_sheet(h):
    x = ONE + h * J
    assert x.log().j / h == pytest.approx(1, rel=1e-14)
    assert x.log().real == pytest.approx(0.5 * math.log1p(-h * h), rel=1e-14, abs=0)
    assert x.amplitude().j / h == pytest.approx(1, rel=1e-14)
    for root in (x.sqrt(), x.roots(2).at(), x.polar().root()):
        assert root.j / h == pytest.approx(0.5, rel=1e-14)
    rotated = I * x
    assert rotated.amplitude().j / h == pytest.approx(1, rel=1e-14)
    assert rotated.log().j / h == pytest.approx(1, rel=1e-14)
    assert (ONE + I * J * h).phase().j / h == pytest.approx(1, rel=1e-14)
    assert (ONE + I * J * h + EPS * I).amplitude().eps_j / h == pytest.approx(1, rel=1e-14)
    assert (-ONE + I * J * h).sqrt().real / h == pytest.approx(0.5, rel=1e-14)


@pytest.mark.parametrize("arg,split", [(2.0**54, 1.0), (1.0, 2.0**54), (1e200, 1e150)])
def test_argument_reduction_before_addition(arg, split):
    x = Ultra(arg, j=split, eps=1)
    ca, sa, cb, sb = math.cos(arg), math.sin(arg), math.cos(split), math.sin(split)
    sine, cosine = x.sin(), x.cos()
    assert (sine.real, sine.j, cosine.real, cosine.j) == pytest.approx(
        (sa * cb, ca * sb, ca * cb, -sa * sb), abs=2e-15
    )
    assert sine.tangent == cosine.primal
    assert cosine.tangent == -sine.primal


@pytest.mark.parametrize(
    "name,z,w,expected",
    [
        ("log", 1e-310, 1e-310, 1.0),
        ("tanh", 20.0, 1e17, 1e17 / math.cosh(20.0) ** 2),
        ("atan", 1e200, 1e200, 1e-200),
        ("atanh", 1e200, 1e200, -1e-200),
    ],
)
def test_divided_variation(name, z, w, expected):
    assert getattr(Ultra.dual(z, w), name)().eps == pytest.approx(expected, rel=1e-14, abs=0)


@pytest.mark.parametrize("kind", [Complex, Binary, Dual])
def test_typed_integral_power(kind):
    assert kind().power(kind(2)) == kind() ** kind(2) == kind()


@pytest.mark.parametrize("angle", [1e-20, -1e-20, math.pi, -math.pi])
def test_angle_wrap(angle):
    assert Polar2D(1, angle).angle == (math.pi if angle == -math.pi else angle)


@pytest.mark.parametrize("a", [1e-200, 1e200])
def test_lengths_avoid_squaring(a):
    assert Complex(a).euler_length == Binary(a).euler_length == a
    assert Binary(0, a).euler_length == a
    assert Binary(a, a).euler_length == 0
    assert Dual(-a, a).euler_length == -a


@pytest.mark.parametrize("base", [I, Complex(0, 1), QI])
def test_integer_subclasses_keep_all_bits(base):
    assert base ** BigInt(2**53 + 1) == base


@pytest.mark.parametrize("m,x", [(3.5, 4), (True, 1), (3, 0.5), (3, False)])
def test_residues_require_integer_inputs(m, x):
    with pytest.raises(TypeError):
        ModularRing(m)(x)
    with pytest.raises(TypeError):
        Residue(m, x)
    assert ModularRing(BigInt(1))(-5).value == 0


def test_product_rounds_after_accumulation():
    for k, i, j in product(range(25, 33), range(8), range(8)):
        h = 2.0**-k
        x, y = Ultra.unit(i) * (1 + h + J), Ultra.unit(j) * (1 - h - J)
        reference = ExactUltra.from_approximate(x) * ExactUltra.from_approximate(y)
        assert x * y == reference.approximate()
    assert Ultra(1e308, 1e308) * Ultra(2, -2) == ZERO
    with pytest.raises(NonFiniteError):
        _ = Ultra(1e308, 1e308) * Ultra(2, 2)


def test_exponential_uses_the_range_of_each_coefficient():
    with localcontext() as ctx:
        ctx.prec = 80
        expected = float(Decimal(-800).exp() * Decimal(1e308))
        large = float(Decimal(710).exp() / Decimal(2).sqrt())
    small = Ultra(-800, eps=1e308).exp()
    assert small.real == 0
    assert small.eps == pytest.approx(expected, rel=2e-15, abs=0)
    assert (Ultra(-800, eps_j=1e308) + I * math.pi / 2).exp().eps_ij == pytest.approx(
        expected, rel=2e-15, abs=0
    )
    wide = Ultra(710, i=math.pi / 4).exp()
    assert (wide.real, wide.i) == pytest.approx((large, large), rel=2e-15)
    with pytest.raises(NonFiniteError):
        Ultra(715).exp()


def test_status_is_independent_of_channel_overflow():
    assert Ultra(1, eps=1e308, eps_j=1e308).determinant() == 1
    assert Ultra(1e308, j=1e308).roots().count == math.inf
    assert Ultra(1e308, j=1e308, eps=1).roots().count == 0
    assert Ultra(1e308, j=1e308).determinant() == 0
