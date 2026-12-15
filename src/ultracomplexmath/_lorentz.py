"""Scale-independent predicates and null directions for observer boosts."""

import math
from decimal import Context, Decimal, localcontext

from ._dyadic import integers
from .core import DomainError, NonFiniteError

type Axis = tuple[float, float, float]
type Triple = tuple[int, int, int]


def _cross(a: Triple, b: Triple) -> Triple:
    x, y, z = a
    u, v, w = b
    return y * w - z * v, z * u - x * w, x * v - y * u


def _dot(a: Triple, b: Triple) -> int:
    return sum(x * y for x, y in zip(a, b, strict=True))


def rest_boost(electric: Axis, magnetic: Axis) -> tuple[Axis, float]:
    # The common denominator cancels. Detect exact zeros *before* rounding
    # either invariant, also for nearly parallel or nearly null fields.
    (a, b, c, x, y, z), _ = integers((*electric, *magnetic))
    e, h = (a, b, c), (x, y, z)
    sx, sy, sz = _cross(e, h)
    scale = max(abs(sx), abs(sy), abs(sz))
    if not scale:
        return (1.0, 0.0, 0.0), 0.0
    diff, twice = _dot(e, e) - _dot(h, h), 2 * _dot(e, h)
    inv = max(abs(diff), abs(twice))
    if not inv:
        raise DomainError("A nonzero null field has no finite energy-rest observer")

    vx, vy, vz = sx / scale, sy / scale, sz / scale
    length = math.hypot(vx, vy, vz)
    norm = math.hypot(diff / inv, twice / inv)
    # 2*r = asinh(2 |S| / hypot(E²-B²,2 E·B)). Separate mantissas and
    # exponents so no intermediate ratio has to exceed the float range.
    shift = scale.bit_length() - inv.bit_length()
    if shift > 512:
        m = scale / (inv << shift)
        double = shift * math.log(2) + math.log(4 * m * length / norm)
    else:
        double = math.asinh((2 * scale / inv) * (length / norm))
    return (vx / length, vy / length, vz / length), double / 2


def _component(u: int, w: int, n2: int, length: Decimal) -> Decimal:
    """Compute u + w*sqrt(n²), rationalizing a cancellation in integers."""
    if u * w < 0:
        return Decimal(u * u - w * w * n2) / (Decimal(u) - w * length)
    return Decimal(u) + w * length


def rapid_boost(axis: Axis, rapidity: float, electric: Axis, magnetic: Axis) -> tuple[Axis, Axis]:
    """Boost one real layer, retaining the two oppositely scaled null parts.

    For a direction d of squared length N, the transverse electric term
    is (N E - d(d·E))/N and the magnetic contribution is (d×B)/sqrt(N).
    Norm rounding in the sum of those two terms is amplified by exp(r).
    Rationalization before taking the square root preserves exact zeros.
    """
    (dx, dy, dz), _ = integers(axis)
    (a, b, c, x, y, z), den = integers((*electric, *magnetic))
    d, e, h = (dx, dy, dz), (a, b, c), (x, y, z)
    n2 = _dot(d, d)
    if rapidity < 0:
        d = (-dx, -dy, -dz)
    with localcontext(Context(prec=50)):
        length = Decimal(n2).sqrt()
        # A nonzero growing component at such a rapidity is out of range
        # even after allowing for the full input binary64 exponent span.
        grow = Decimal.from_float(min(abs(rapidity), 20000.0)).exp()
        divisor = Decimal(2 * n2 * den)

        def transform(v: Triple, other: Triple, sign: int) -> Axis:
            dot = _dot(d, v)
            out = []
            for pos, field, cross in zip(d, v, _cross(d, other), strict=True):
                parallel = pos * dot
                u = n2 * field - parallel
                w = sign * cross
                high = _component(u, w, n2, length) * grow
                low = _component(u, -w, n2, length) / grow
                result = float((2 * parallel + high + low) / divisor)
                if not math.isfinite(result):
                    raise NonFiniteError("Boosted field exceeds binary64")
                out.append(result)
            return out[0], out[1], out[2]

        return transform(e, h, 1), transform(h, e, -1)
