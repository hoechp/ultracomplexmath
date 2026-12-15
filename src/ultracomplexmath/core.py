"""The real algebra R[i, j, eps] / (i²+1, j²-1, eps²).

All generators commute. Public coefficients retain the original Java order:
1, j, i, ij, eps, eps*j, eps*i, eps*ij.
"""

from __future__ import annotations

import cmath
import math
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass, fields
from typing import TYPE_CHECKING, Literal

from . import _dyadic, _elementary

if TYPE_CHECKING:
    from .polar import PolarForm, UltraRoots


class NonInvertibleError(ZeroDivisionError):
    """At least one complex body channel is zero (a zero divisor or zero)."""


class DomainError(ValueError):
    """The requested principal function is undefined at this argument."""


class NonFiniteError(ArithmeticError):
    """A coefficient or intermediate result is outside finite float arithmetic."""


type Channel = tuple[complex, complex]
type Scalar = "Ultra | int | float | complex"
type ComplexFunction = Callable[[complex], complex]
type Variation = Callable[[complex, complex], complex]
BASIS = ("1", "j", "i", "i*j", "eps", "eps*j", "eps*i", "eps*i*j")


def _canonical(z: complex) -> complex:
    """Choose +0 on both cut coordinates; coefficient storage has no cut-side bit."""
    return complex(z.real or 0.0, z.imag or 0.0)


def _finite(z: complex) -> complex:
    if not cmath.isfinite(z):
        raise NonFiniteError("Complex channel overflowed finite floating-point range")
    return _canonical(z)


def _half_sum(a: float, b: float) -> float:
    total = a + b
    return total / 2 if math.isfinite(total) else a / 2 + b / 2


def _integer_channel_quotient(
    numerator: tuple[int, ...], divisor: tuple[int, ...], sign: int
) -> tuple[tuple[int, int, int, int], int]:
    """Four integer numerators over one denominator for a complex-dual quotient.

    Write the channel as (a + eps*u)/(b + eps*v). With N=|b|² and
    C=a*conj(b), the body is C/N and the tangent is (N*u-C*v)*conj(b)/N².
    The caller has already checked that both channel bodies b are nonzero.
    """
    ar, ai, ur, ui = (numerator[i] + sign * numerator[i + 1] for i in (0, 2, 4, 6))
    br, bi, vr, vi = (divisor[i] + sign * divisor[i + 1] for i in (0, 2, 4, 6))
    norm = br * br + bi * bi
    cr, ci = ar * br + ai * bi, ai * br - ar * bi
    dr = norm * ur - (cr * vr - ci * vi)
    di = norm * ui - (cr * vi + ci * vr)
    return (cr * norm, ci * norm, dr * br + di * bi, di * br - dr * bi), norm * norm


@dataclass(frozen=True, slots=True)
class Ultra:
    """Immutable eight-component number with exact equality and explicit isclose.

    Arithmetic accepts Ultra, int, float and Python complex operands. Constructors
    and operations reject NaN and infinity. Use ``coefficients`` for serialization.
    """

    real: float = 0.0
    j: float = 0.0
    i: float = 0.0
    ij: float = 0.0
    eps: float = 0.0
    eps_j: float = 0.0
    eps_i: float = 0.0
    eps_ij: float = 0.0

    def __post_init__(self) -> None:
        for field in fields(self):
            value = getattr(self, field.name)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"{field.name} must be a real int or float")
            value = float(value)
            if not math.isfinite(value):
                raise NonFiniteError(f"{field.name} must be finite")
            object.__setattr__(self, field.name, value or 0.0)

    @classmethod
    def coerce(cls, value: Scalar) -> Ultra:
        """Embed a real/complex scalar or return an existing Ultra unchanged."""
        if isinstance(value, cls):
            return value
        if isinstance(value, bool):
            raise TypeError("Boolean values are not algebra scalars")
        if isinstance(value, complex):
            return cls(real=value.real, i=value.imag)
        if isinstance(value, (int, float)):
            return cls(real=value)
        raise TypeError(f"Cannot embed {type(value).__name__} in Ultra")

    @classmethod
    def from_coefficients(cls, values: Iterable[float]) -> Ultra:
        coefficients = tuple(values)
        if len(coefficients) != 8:
            raise ValueError("Exactly eight coefficients are required")
        return cls(*coefficients)

    @classmethod
    def unit(cls, index: int) -> Ultra:
        if type(index) is not int or not 0 <= index < 8:
            raise ValueError("Basis index must be an integer in 0..7")
        return cls(*(float(k == index) for k in range(8)))

    @classmethod
    def complex(cls, real: float, imag: float = 0.0) -> Ultra:
        return cls(real=real, i=imag)

    @classmethod
    def split(cls, real: float, imag: float = 0.0) -> Ultra:
        return cls(real=real, j=imag)

    @classmethod
    def dual(cls, real: float, tangent: float = 0.0) -> Ultra:
        return cls(real=real, eps=tangent)

    @property
    def coefficients(self) -> tuple[float, ...]:
        return (self.real, self.j, self.i, self.ij, self.eps, self.eps_j, self.eps_i, self.eps_ij)

    def __iter__(self) -> Iterator[float]:
        return iter(self.coefficients)

    def __str__(self) -> str:
        terms = []
        for coefficient, basis in zip(self, BASIS, strict=True):
            if coefficient:
                # repr preserves enough digits to round-trip through Formula.
                term = repr(abs(coefficient))
                if basis != "1":
                    term += "*" + basis
                sign = "-" if coefficient < 0 else "+"
                terms.append((sign, term))
        if not terms:
            return "0"
        first_sign, first = terms[0]
        return (
            ("-" if first_sign == "-" else "")
            + first
            + "".join(f" {sign} {term}" for sign, term in terms[1:])
        )

    def __bool__(self) -> bool:
        return any(self)

    @property
    def nonzero_components(self) -> tuple[tuple[int, float], ...]:
        return tuple((i, c) for i, c in enumerate(self) if c)

    def euler_angle_component(self, index: int) -> float:
        Ultra.unit(index)  # Validate the public basis index.
        return self.log().coefficients[index]

    def euler_length_component(self, index: int) -> float:
        return math.exp(self.euler_angle_component(index))

    @property
    def euler_length(self) -> float:
        return self.euler_length_component(0)

    def __abs__(self) -> float:
        """Euclidean coefficient norm; not a multiplicative algebra norm."""
        return math.hypot(*self)

    def isclose(self, other: Scalar, *, rel_tol: float = 1e-10, abs_tol: float = 1e-12) -> bool:
        """Compare each coefficient; approximate equality is never used by ==."""
        value = self.coerce(other)
        return all(
            math.isclose(a, b, rel_tol=rel_tol, abs_tol=abs_tol)
            for a, b in zip(self, value, strict=True)
        )

    def __neg__(self) -> Ultra:
        return Ultra(*(-x for x in self))

    def __pos__(self) -> Ultra:
        return self

    def __add__(self, other: Scalar) -> Ultra:
        try:
            value = self.coerce(other)
        except TypeError:
            return NotImplemented
        return Ultra(*(a + b for a, b in zip(self, value, strict=True)))

    __radd__ = __add__

    def __sub__(self, other: Scalar) -> Ultra:
        try:
            value = self.coerce(other)
        except TypeError:
            return NotImplemented
        return self + -value

    def __rsub__(self, other: Scalar) -> Ultra:
        return self.coerce(other) - self

    def __mul__(self, other: Scalar) -> Ultra:
        try:
            value = self.coerce(other)
        except TypeError:
            return NotImplemented
        try:
            return Ultra(*_dyadic.product(self.coefficients, value.coefficients))
        except OverflowError as error:
            raise NonFiniteError("Product coefficient exceeds binary64") from error

    __rmul__ = __mul__

    def channels(self) -> tuple[Channel, Channel]:
        """Return (z+, w+), (z-, w-) for z + eps*w in each j eigenspace."""
        return (
            (
                _finite(complex(self.real + self.j, self.i + self.ij)),
                _finite(complex(self.eps + self.eps_j, self.eps_i + self.eps_ij)),
            ),
            (
                _finite(complex(self.real - self.j, self.i - self.ij)),
                _finite(complex(self.eps - self.eps_j, self.eps_i - self.eps_ij)),
            ),
        )

    @classmethod
    def from_channels(cls, plus: Channel, minus: Channel) -> Ultra:
        zp, wp = map(_finite, map(complex, plus))
        zm, wm = map(_finite, map(complex, minus))
        # Avoid both overflow in a+b and premature underflow in a/2+b/2.
        a = complex(_half_sum(zp.real, zm.real), _half_sum(zp.imag, zm.imag))
        b = complex(_half_sum(zp.real, -zm.real), _half_sum(zp.imag, -zm.imag))
        c = complex(_half_sum(wp.real, wm.real), _half_sum(wp.imag, wm.imag))
        d = complex(_half_sum(wp.real, -wm.real), _half_sum(wp.imag, -wm.imag))
        return cls(a.real, b.real, a.imag, b.imag, c.real, d.real, c.imag, d.imag)

    @property
    def is_invertible(self) -> bool:
        return (self.real, self.i) not in ((self.j, self.ij), (-self.j, -self.ij))

    def inverse(self) -> Ultra:
        """Reciprocal, preserving mixed coefficients through channel cancellation."""
        return ONE / self

    def __truediv__(self, other: Scalar) -> Ultra:
        try:
            value = self.coerce(other)
        except TypeError:
            return NotImplemented
        if not value.is_invertible:
            raise NonInvertibleError("Divisor has a zero body channel")
        if not any(value.coefficients[1:]):
            return Ultra(*(x / value.real for x in self))

        # All binary64 denominators are powers of two. A common scale cancels
        # from the quotient, so channel arithmetic needs only Python integers.
        scaled, _ = _dyadic.integers((*self, *value))
        numerator, divisor = scaled[:8], scaled[8:]
        plus, dp = _integer_channel_quotient(numerator, divisor, 1)
        minus, dm = _integer_channel_quotient(numerator, divisor, -1)
        denominator = 2 * dp * dm
        result: list[float] = []
        try:
            for p, m in zip(plus, minus, strict=True):
                left, right = p * dm, m * dp
                result.extend(((left + right) / denominator, (left - right) / denominator))
            return Ultra(*result)
        except OverflowError as error:
            raise NonFiniteError("Quotient coefficient exceeds binary64") from error

    def __rtruediv__(self, other: Scalar) -> Ultra:
        return self.coerce(other) / self

    def __pow__(self, exponent: Scalar) -> Ultra:
        """Raise to a scalar power, preserving the parity of integer exponents.

        Zero exponents return one. Negative integers require a unit.
        The real half power uses sqrt. Other nonintegral powers use
        exp(log(self) * exponent) with the two principal phases.
        """
        # An exact Python integer must never pass through binary64: parity and
        # the exponent itself may be lost, even for bounded results such as i**n.
        if isinstance(exponent, int) and not isinstance(exponent, bool):
            return self._integer_power(int(exponent))
        power = self.coerce(exponent)
        if not any(power.coefficients[1:]) and power.real.is_integer():
            return self._integer_power(int(power.real))
        if power == Ultra(0.5):
            return self.sqrt()
        return (self.log() * power).exp()

    def _integer_power(self, n: int) -> Ultra:
        factor = self if n >= 0 else self.inverse()
        n = abs(n)
        result = ONE
        while n:
            if n & 1:
                result = result * factor
            n >>= 1
            if n:
                factor = factor * factor
        return result

    def __rpow__(self, base: Scalar) -> Ultra:
        return self.coerce(base) ** self

    def conjugate(self, generator: Literal["i", "j", "eps"] = "i") -> Ultra:
        """Flip one generator's sign, a genuine involutive algebra automorphism."""
        try:
            bit = {"i": 2, "j": 1, "eps": 4}[generator]
        except KeyError:
            raise ValueError("Generator must be i, j or eps") from None
        return Ultra(*(c * (-1 if k & bit else 1) for k, c in enumerate(self)))

    def determinant(self) -> float:
        """Determinant of the real 8×8 map y -> self*y (not Java's det())."""
        (a, b, c, d), scale = _dyadic.integers(self.coefficients[:4])
        plus = (a + b) ** 2 + (c + d) ** 2
        minus = (a - b) ** 2 + (c - d) ** 2
        try:
            return (plus * minus) ** 2 / scale**8
        except OverflowError as error:
            raise NonFiniteError("Determinant overflow") from error

    @property
    def primal(self) -> Ultra:
        return Ultra(*self.coefficients[:4])

    @property
    def tangent(self) -> Ultra:
        """Coefficient of eps, as a value in the complex/split body algebra."""
        return Ultra(*self.coefficients[4:])

    def with_tangent(self, value: Scalar) -> Ultra:
        seed = self.coerce(value)
        if any(seed.coefficients[4:]):
            raise ValueError("A tangent seed must not itself contain epsilon")
        return self.primal + EPS * seed

    def real_part(self) -> Ultra:
        """Complex-real part retaining split structure and epsilon derivatives."""
        return Ultra(self.real, self.j, eps=self.eps, eps_j=self.eps_j)

    def imag_part(self) -> Ultra:
        return Ultra(self.i, self.ij, eps=self.eps_i, eps_j=self.eps_ij)

    def abs2(self) -> Ultra:
        """Intensity, including 2*Re(conj(z)*dz) in each tangent channel."""
        return self * self.conjugate("i")

    def amplitude(self) -> Ultra:
        """Per-mode |z| and its real directional derivative (not holomorphic)."""
        result: list[Channel] = []
        for z, w in self.channels():
            radius = abs(z)
            if not radius:
                if w:
                    raise DomainError(
                        "Amplitude is not differentiable at a zero with nonzero tangent"
                    )
                result.append((0j, 0j))
            else:
                derivative = (z.real / radius) * w.real + (z.imag / radius) * w.imag
                result.append((_finite(complex(radius)), _finite(complex(derivative))))
        out = Ultra.from_channels(result[0], result[1])
        if not out.real or abs(out.j) > out.real / 2:
            return out
        # The odd radius is Re(conj(A) B) divided by the even radius.
        odd = _dyadic.real_dot_over(complex(self.real, self.i), complex(self.j, self.ij), out.real)
        if not self.tangent:
            return Ultra(out.real, odd)
        try:
            u, v = _dyadic.amplitude_seed(self.coefficients, out.real, odd)
            return Ultra(out.real, odd, eps=u, eps_j=v)
        except OverflowError as error:
            raise NonFiniteError("Amplitude variation exceeds binary64") from error

    def phase(self) -> Ultra:
        """Per-mode principal phase and local unwrapped derivative Im(dz/z).

        At the negative real cut the value is +pi; the tangent describes a
        continuous local lift, not the discontinuous principal-value map.
        """
        return self.log().imag_part()

    def _lift(self, name: str, function: ComplexFunction, variation: Variation) -> Ultra:
        result = []
        for label, (z, w) in zip(("+", "-"), self.channels(), strict=True):
            try:
                body = _finite(function(z))
                # sqrt(0) and asin(1) exist when no tangent is requested.
                tangent = _finite(variation(z, w)) if w else 0j
            except OverflowError as error:
                raise NonFiniteError(f"{name} overflow in {label} channel") from error
            except (ValueError, ZeroDivisionError) as error:
                raise DomainError(
                    f"{name} undefined in {label} channel at {z}, tangent {w}"
                ) from error
            result.append((body, tangent))
        return Ultra.from_channels(result[0], result[1])

    def exp(self) -> Ultra:
        """Exponential retaining small mixed components in the defining basis.

        Write the body as a + i*c + j*(b + i*d). Channel subtraction
        loses the O(c*d) j coefficient when c and d are small. The product
        exp(a+i*c) * (cosh(b+i*d) + j*sinh(b+i*d)) avoids that subtraction.
        Scaled real factors also avoid an overflowing cosh(b) when a is
        sufficiently negative that the complete result is representable.
        """
        if abs(self.real) + abs(self.j) > 680:
            try:
                return Ultra(*_elementary.extreme_exp(self.coefficients))
            except OverflowError as error:
                raise NonFiniteError("Exponential exceeds binary64") from error
        if abs(self.j) < 0.5:
            scale = math.exp(self.real)
            even = scale * math.cosh(self.j)
            odd = scale * math.sinh(self.j)
        else:
            plus = math.exp(self.real + self.j)
            minus = math.exp(self.real - self.j)
            even = _half_sum(plus, minus)
            odd = _half_sum(plus, -minus)
        phase = complex(math.cos(self.i), math.sin(self.i))
        cosine, sine = math.cos(self.ij), math.sin(self.ij)
        a = phase * complex(even * cosine, odd * sine)
        b = phase * complex(odd * cosine, even * sine)
        body = Ultra(real=a.real, i=a.imag, j=b.real, ij=b.imag)
        return body.with_tangent(body * self.tangent)

    def log(self, base: Scalar | None = None, *, branches: tuple[int, int] = (0, 0)) -> Ultra:
        """Logarithm with integer turns in positive and negative channel order.

        Add 2π times each branch index to the respective principal phase
        in radians. A vanishing body channel raises DomainError. With a
        base, divide by its principal logarithm, which must be a unit.
        """
        if len(branches) != 2 or any(type(k) is not int for k in branches):
            raise ValueError("branches must contain two integers")
        (p, _), (m, _) = self.primal.channels()
        if not p or not m:
            raise DomainError("Logarithm undefined at a zero body channel")
        parts = _elementary.log_coordinates(
            complex(self.real, self.i),
            complex(self.j, self.ij),
            p,
            m,
            cmath.phase(p),
            cmath.phase(m),
        )
        result = Ultra(*parts)
        if self.tangent:
            result = result.with_tangent(self.tangent / self.primal)
        if branches != (0, 0):
            result += Ultra.from_channels(
                (2j * math.pi * branches[0], 0j), (2j * math.pi * branches[1], 0j)
            )
        return result if base is None else result / Ultra.coerce(base).log()

    ln = log

    def sqrt(self) -> Ultra:
        """Choose the principal complex square root in each body channel.

        At a zero body, a nonzero variation raises DomainError. The zero
        channel gets the zero representative of its free tangent family.
        Regular tangents use the derivative on the selected sheet.
        """
        if not self.is_invertible:
            return self._lift(
                "sqrt", cmath.sqrt, lambda z, w: _elementary.quotient(w, 2 * cmath.sqrt(z))
            )
        (p, _), (m, _) = self.primal.channels()
        left, right = cmath.sqrt(p), cmath.sqrt(m)
        u, v = (left + right) / 2, (left - right) / 2
        # 2uv = B. On opposite sides of the cut the small component
        # can be the even one. Recover it using the larger denominator.
        b = complex(self.j, self.ij)
        if abs(u) >= abs(v):
            v = _elementary.quotient(b, 2 * u)
        else:
            u = _elementary.quotient(b, 2 * v)
        result = Ultra(u.real, v.real, u.imag, v.imag)
        if not self.tangent:
            return result
        return result.with_tangent(self.tangent / (2 * result))

    def polar(self, *, previous: PolarForm | None = None) -> PolarForm:
        """Decompose a unit and optionally lift both phases from the last sample.

        Each true phase increment must be smaller than π in magnitude.
        A zero body channel or a half turn within four ulps of π raises
        DomainError. An entire missed turn cannot be detected from endpoints.
        """
        from .polar import PolarForm

        return PolarForm.from_value(self, previous=previous)

    def roots(self, degree: int = 2) -> UltraRoots:
        """Describe all roots for a positive integer degree without enumerating them.

        Above degree one, a nonzero pure tangent channel makes the set
        empty. A zero channel admits any complex tangent. Use count, strata
        and at to distinguish these cases before enumerating representatives.
        """
        from .polar import UltraRoots

        return UltraRoots(self, degree)

    def _trig(self, cosine: bool) -> Ultra:
        # sin(a+j*b) = sin(a)cos(b) + j*cos(a)sin(b), and likewise for cos.
        # Reduce the real arguments separately, even at very different scales.
        # Only the hyperbolic factors can overflow.
        a, b = complex(self.real, self.i), complex(self.j, self.ij)
        if abs(a.imag) + abs(b.imag) > 700:
            if cosine:
                return self._lift("cos", cmath.cos, lambda z, w: -w * cmath.sin(z))
            return self._lift("sin", cmath.sin, lambda z, w: w * cmath.cos(z))
        sa, ca, sb, cb = cmath.sin(a), cmath.cos(a), cmath.sin(b), cmath.cos(b)
        s, sj = sa * cb, ca * sb
        c, cj = ca * cb, -sa * sb
        sin_body = Ultra(s.real, sj.real, s.imag, sj.imag)
        cos_body = Ultra(c.real, cj.real, c.imag, cj.imag)
        if cosine:
            return cos_body.with_tangent(-sin_body * self.tangent)
        return sin_body.with_tangent(cos_body * self.tangent)

    def sin(self) -> Ultra:
        return self._trig(False)

    def cos(self) -> Ultra:
        return self._trig(True)

    def tan(self) -> Ultra:
        return self._lift(
            "tan", cmath.tan, lambda z, w: _elementary.tanh_seed(complex(-z.imag, z.real), w)
        )

    def sinh(self) -> Ultra:
        return self._lift("sinh", cmath.sinh, lambda z, w: w * cmath.cosh(z))

    def cosh(self) -> Ultra:
        return self._lift("cosh", cmath.cosh, lambda z, w: w * cmath.sinh(z))

    def tanh(self) -> Ultra:
        return self._lift("tanh", cmath.tanh, _elementary.tanh_seed)

    def sec(self) -> Ultra:
        return self.cos().inverse()

    def csc(self) -> Ultra:
        return self.sin().inverse()

    def cot(self) -> Ultra:
        return self.cos() / self.sin()

    def sech(self) -> Ultra:
        return self.cosh().inverse()

    def csch(self) -> Ultra:
        return self.sinh().inverse()

    def coth(self) -> Ultra:
        return self.cosh() / self.sinh()

    def asin(self) -> Ultra:
        """Principal arcsine, with the local inverse tangent on the selected sheet."""
        return self._lift("asin", cmath.asin, _elementary.asin_seed)

    def acos(self) -> Ultra:
        """Principal arccosine. A nonzero seed at either endpoint is singular."""
        return self._lift("acos", cmath.acos, lambda z, w: -_elementary.asin_seed(z, w))

    def atan(self) -> Ultra:
        return self._lift("atan", cmath.atan, _elementary.atan_seed)

    def asinh(self) -> Ultra:
        """Principal inverse hyperbolic sine, retaining the chosen cut side."""
        return self._lift("asinh", cmath.asinh, _elementary.asinh_seed)

    def acosh(self) -> Ultra:
        """Principal inverse hyperbolic cosine and its local inverse tangent."""
        return self._lift("acosh", cmath.acosh, _elementary.acosh_seed)

    def atanh(self) -> Ultra:
        return self._lift("atanh", cmath.atanh, _elementary.atanh_seed)

    def asec(self) -> Ultra:
        return self.inverse().acos()

    def acsc(self) -> Ultra:
        return self.inverse().asin()

    def acot(self) -> Ultra:
        return Ultra(math.pi / 2) - self.atan()

    def asech(self) -> Ultra:
        return self.inverse().acosh()

    def acsch(self) -> Ultra:
        return self.inverse().asinh()

    def acoth(self) -> Ultra:
        return self.inverse().atanh()


ZERO = Ultra()
ONE = Ultra(1)
I = Ultra(i=1)
J = Ultra(j=1)
EPS = Ultra(eps=1)
