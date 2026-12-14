"""Boundary cases for local inverses and roots in a specified plane."""

import cmath
from itertools import product

import pytest

from ultracomplexmath import Binary, DomainError, Dual, Ultra


@pytest.mark.parametrize(
    "name,forward",
    [
        ("asin", "sin"),
        ("acos", "cos"),
        ("asinh", "sinh"),
        ("acosh", "cosh"),
    ],
)
def test_local_inverse_recovers_both_channel_seeds(name, forward):
    for x, y in product(
        (-20, -2, -1.25, -0.25, 0.25, 1.25, 2, 20), (0.0, -1e-14, 1e-14, -0.03, 0.03)
    ):
        z = complex(y, x) if name == "asinh" else complex(x, y)
        value = Ultra.from_channels((z, 1.25 - 4j), (-z, -1 + 2j))
        inverse = getattr(value, name)()
        for (u, _), (v, _) in zip(inverse.channels(), value.channels(), strict=True):
            assert u == pytest.approx(getattr(cmath, name)(v), abs=2e-14)
        recovered = getattr(inverse, forward)()
        assert recovered.isclose(value, rel_tol=1e-13, abs_tol=1e-13)


@pytest.mark.parametrize("name,z", [("asin", 1), ("acos", 1), ("asinh", 1j), ("acosh", 1)])
def test_endpoints_allow_values_but_no_nonzero_variation(name, z):
    for endpoint in (z, -z):
        assert getattr(Ultra.coerce(endpoint), name)().channels()[0][0] == pytest.approx(
            getattr(cmath, name)(complex(endpoint.real or 0.0, endpoint.imag or 0.0))
        )
        with pytest.raises(DomainError):
            getattr(Ultra.from_channels((endpoint, 1 + 2j), (0.5, 0)), name)()


@pytest.mark.parametrize(
    "name,forward", [("asec", "sec"), ("acsc", "csc"), ("acsch", "csch"), ("asech", "sech")]
)
def test_reciprocal_compositions(name, forward):
    value = Ultra.from_channels((0.5, 1.25 - 4j), (0.5j, 3j))
    assert getattr(getattr(value, name)(), forward)().isclose(value, abs_tol=1e-13)


@pytest.mark.parametrize("kind", [Binary, Dual])
def test_root_domain_does_not_depend_on_the_scale(kind):
    for k in range(-300, 21, 5):
        h = 10.0**k
        for value in (kind(-h), kind(0, h), kind(-h, h)):
            assert not value.roots(2).values
            for root in (value.sqrt, lambda value=value: value**0.5):
                with pytest.raises(DomainError):
                    root()
        for v in (kind(h), kind(h, h), kind(h, -h), kind(h, h / 4)):
            principal = v.sqrt()
            assert principal in v.roots(2).values
            for root in v.roots(2).values:
                result = root * root
                assert (result.real / h, result.imag / h) == pytest.approx(
                    (v.real / h, v.imag / h), abs=2e-15
                )
