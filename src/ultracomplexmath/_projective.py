"""Projective comparisons with no privileged affine chart."""

import math
from fractions import Fraction

from ._dyadic import integers
from .core import NonFiniteError, Ultra
from .exact import ExactChannel, ExactComplex, ExactUltra

# A rank-one Hermitian projector has trace one. Store P00 and P01.
type Pair = tuple[Fraction, ExactComplex]


def _project(x: ExactChannel, y: ExactChannel) -> tuple[Pair, Pair]:
    a, da = x
    b, db = y
    norm = a.determinant + b.determinant
    aa = 2 * (da * a.conjugate()).real
    dn = aa + 2 * (db * b.conjugate()).real
    diag = a.determinant / norm
    off = (a * b.conjugate()) / norm
    return (diag, off), (
        (aa - diag * dn) / norm,
        (da * b.conjugate() + a * db.conjugate() - off * dn) / norm,
    )


def _norm_sq(p: Pair) -> Fraction:
    # Frobenius norm squared / 2 of a traceless Hermitian matrix.
    return p[0] * p[0] + p[1].determinant


def _distance_sq(a: Pair, b: Pair) -> Fraction:
    return _norm_sq((a[0] - b[0], a[1] - b[1]))


def close_pairs(x: Ultra, y: Ultra, u: Ultra, v: Ultra, rel_tol: float, abs_tol: float) -> bool:
    if any(not math.isfinite(t) or t < 0 for t in (rel_tol, abs_tol)):
        raise ValueError("Projective tolerances must be finite and nonnegative")
    rel2 = Fraction(rel_tol) ** 2
    abs2 = Fraction(abs_tol) ** 2
    # Compare squared distances before any rounding, also for tangents whose
    # affine representation would lie outside the binary64 exponent range.
    channels = [ExactUltra.from_approximate(a).channels() for a in (x, y, u, v)]
    for a, b, c, d in zip(*channels, strict=True):
        p, dp = _project(a, b)
        q, dq = _project(c, d)
        if _distance_sq(p, q) > max(rel2, abs2):
            return False
        if _distance_sq(dp, dq) > max(abs2, rel2 * max(_norm_sq(dp), _norm_sq(dq))):
            return False
    return True


def unit_determinant(a: Ultra, b: Ultra, c: Ultra, d: Ultra) -> bool:
    """Test both body determinants without forming floating-point products."""
    values, _ = integers(k for entry in (a, b, c, d) for k in entry.coefficients[:4])
    for sign in (1, -1):
        x, y, u, v, p, q, w, z = (values[i] + sign * values[i + 1] for i in range(0, 16, 2))
        if x * w - y * z == u * p - v * q and x * z + y * w == u * q + v * p:
            return False
    return True


def homogeneous(*values: ExactUltra) -> tuple[Ultra, ...]:
    """Round a projective result, changing its common scale only if necessary."""
    largest = max(abs(x) for value in values for x in value)
    if not largest:
        raise NonFiniteError("Projective result has no representable coordinate")
    exponent = largest.numerator.bit_length() - largest.denominator.bit_length()
    if exponent >= 1023 or exponent < -1022:
        scale = Fraction(2) ** (-exponent)
        values = tuple(x * scale for x in values)
    try:
        return tuple(v.approximate() for v in values)
    except OverflowError as error:
        raise NonFiniteError("Homogeneous coordinates exceed binary64") from error


def as_exact(*values: Ultra) -> tuple[ExactUltra, ...]:
    return tuple(map(ExactUltra.from_approximate, values))
