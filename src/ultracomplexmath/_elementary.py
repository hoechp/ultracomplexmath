"""Local complex variations shared by the two split channels.

Each variation acts on the seed itself. Forming a rounded reciprocal and
multiplying by the seed afterwards can overflow even for a unit answer.
"""

import cmath
import math
from fractions import Fraction


def quotient(w: complex, z: complex) -> complex:
    """Divide the seed by z, avoiding spurious overflow in the complex quotient."""
    if max(abs(z.real), abs(z.imag), abs(w.real), abs(w.imag)) < 2.0**1022:
        return w / z
    a, b = Fraction(w.real), Fraction(w.imag)
    c, d = Fraction(z.real), Fraction(z.imag)
    norm = c * c + d * d
    return complex((a * c + b * d) / norm, (b * c - a * d) / norm)


def _root_product(w: complex, left: complex, right: complex) -> complex:
    # Preserve the sides of the cuts chosen by cmath for the *input* z.
    # In particular 1-z need not retain the sign of -z.imag on older Pythons.
    a, b = cmath.sqrt(left), cmath.sqrt(right)
    divisor = a * b
    if not cmath.isfinite(divisor):
        return quotient(quotient(w, a), b)
    return quotient(w, divisor)


def asin_seed(z: complex, w: complex) -> complex:
    return _root_product(w, complex(1 - z.real, -z.imag), complex(1 + z.real, z.imag))


def asinh_seed(z: complex, w: complex) -> complex:
    return _root_product(w, complex(1 + z.imag, -z.real), complex(1 - z.imag, z.real))


def acosh_seed(z: complex, w: complex) -> complex:
    return _root_product(w, complex(z.real - 1, z.imag), complex(z.real + 1, z.imag))


def atan_seed(z: complex, w: complex) -> complex:
    if max(abs(z.real), abs(z.imag)) > 2:
        return quotient(quotient(w, z), z + 1 / z)
    return quotient(w, complex(z.real, z.imag - 1) * complex(z.real, z.imag + 1))


def atanh_seed(z: complex, w: complex) -> complex:
    if max(abs(z.real), abs(z.imag)) > 2:
        return quotient(quotient(w, z), 1 / z - z)
    return quotient(w, (1 - z) * (1 + z))


def tanh_seed(z: complex, w: complex) -> complex:
    """Differentiate with 1/cosh², even when tanh has saturated to one."""
    if abs(z.real) > 750:
        return 0j  # even the largest finite seed underflows
    if abs(z.real) > 350:
        if z.real < 0:
            z = -z
        small = cmath.exp(-z)
        return ((w * small) * 4) * small
    ch = cmath.cosh(z)
    return quotient(w, ch * ch)


def log_coordinates(
    a: complex, b: complex, p: complex, m: complex, ap: float, am: float
) -> tuple[float, float, float, float]:
    """Log moduli and phases in the coefficient basis on the selected sheets."""
    lp, lm = cmath.log(p).real, cmath.log(m).real
    scale = max(abs(a.real), abs(a.imag), abs(b.real), abs(b.imag))
    x, y = a / scale, b / scale
    dot = x.conjugate() * y
    norm = abs(x) ** 2 + abs(y) ** 2
    ratio = 2 * dot.real / norm
    rho = math.atanh(ratio) / 2 if abs(ratio) < 0.5 else (lp - lm) / 2
    radius = (lp + lm) / 2
    if not a.imag and not b.imag and abs(b.real) < abs(a.real) / 2:
        t = b.real / a.real
        radius = math.log(abs(a.real)) + 0.5 * math.log1p(-t * t)
        rho = math.atanh(t)

    def half_angle(z: complex, target: float) -> float:
        if abs(z) < 1e-8 * norm:
            return target / 2
        angle = cmath.phase(z)
        return (angle + math.tau * round((target - angle) / math.tau)) / 2

    product = x * x - y * y
    relative = complex(abs(x) ** 2 - abs(y) ** 2, 2 * dot.imag)
    return radius, rho, half_angle(product, ap + am), half_angle(relative, ap - am)


def extreme_exp(coefficients: tuple[float, ...]) -> tuple[float, ...]:
    """Delay binary64 rounding until both the phase and the seed are applied."""
    from decimal import Context, Decimal, localcontext

    def scaled(t: Decimal) -> Decimal:
        if t > 712:
            raise OverflowError("Exponential exceeds every finite coefficient pair")
        return t.exp() if t >= -1600 else Decimal(0)

    with localcontext(Context(prec=90)):
        a, b, _, _, u, v, w, x = map(Decimal.from_float, coefficients)
        if abs(b) < Decimal("1e-24"):
            even = scaled(a)
            odd = even * b
        else:
            p, m = scaled(a + b), scaled(a - b)
            even, odd = (p + m) / 2, (p - m) / 2
        i, j = coefficients[2:4]
        c, s, d, t = map(Decimal.from_float, (math.cos(i), math.sin(i), math.cos(j), math.sin(j)))
        re = c * even * d - s * odd * t
        split = c * odd * d - s * even * t
        im = s * even * d + c * odd * t
        cross = s * odd * d + c * even * t
        result = (
            re,
            split,
            im,
            cross,
            re * u + split * v - im * w - cross * x,
            re * v + split * u - im * x - cross * w,
            re * w + split * x + im * u + cross * v,
            re * x + split * w + im * v + cross * u,
        )
        return tuple(map(float, result))
