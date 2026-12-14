"""Local complex variations shared by the two split channels.

Each variation acts on the seed itself. Forming a rounded reciprocal and
multiplying by the seed afterwards can overflow even for a unit answer.
"""

import cmath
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
