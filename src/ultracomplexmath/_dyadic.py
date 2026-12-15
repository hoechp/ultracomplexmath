"""Integer coordinates for exact predicates on the supplied binary floats."""

from collections.abc import Iterable


def integers(values: Iterable[float]) -> tuple[tuple[int, ...], int]:
    """Return n and d such that each input equals n[k]/d, d a power of two."""
    pairs = [v.as_integer_ratio() for v in values]
    d = max(q for _, q in pairs)
    bits = d.bit_length()
    return tuple(n << (bits - q.bit_length()) for n, q in pairs), d


def product(left: tuple[float, ...], right: tuple[float, ...]) -> tuple[float, ...]:
    """Convolve the two binary inputs, rounding each complete coefficient once.

    A single term needs no accumulator. Several rounded products can lose all
    their significant digits before fsum even sees them, or overflow on the
    way to an exact zero. Aligning the denominators keeps both cases finite.
    """
    a = [(k, x) for k, x in enumerate(left) if x]
    b = [(k, x) for k, x in enumerate(right) if x]
    if not a or not b:
        return (0.0,) * 8
    if len(a) > len(b):
        a, b = b, a
    if len(a) == 1:
        i, v = a[0]
        simple = [0.0] * 8
        for j, w in b:
            common = i & j
            if not common & 4:
                simple[i ^ j] = (-v if common & 2 else v) * w
        return tuple(simple)
    ns, d = integers(x for _, x in a + b)
    aa = zip((k for k, _ in a), ns[: len(a)], strict=True)
    bb = list(zip((k for k, _ in b), ns[len(a) :], strict=True))
    sums = [0] * 8
    for i, x in aa:
        for j, y in bb:
            common = i & j
            if not common & 4:
                sums[i ^ j] += (-x if common & 2 else x) * y
    den = d * d
    return tuple(n / den for n in sums)


def real_dot_over(x: complex, y: complex, divisor: float) -> float:
    """Re(conj(x)*y)/divisor with no intermediate exponent restrictions."""
    (a, b, c, d, e), q = integers((x.real, x.imag, y.real, y.imag, divisor))
    return (a * c + b * d) / (q * e)


def vanishing(a: float, b: float, c: float, d: float) -> tuple[bool, bool]:
    """Which of (a+i*c) ± (b+i*d) vanish? No additions are needed."""
    return (a, c) == (-b, -d), (a, c) == (b, d)


def amplitude_seed(value: tuple[float, ...], even: float, odd: float) -> tuple[float, float]:
    """Solve |z| d|z| = Re(conj(z) dz) retaining the two small differences."""
    (a, b, c, d, u, v, w, x, r, s), q = integers((*value, even, odd))
    one = a * u + b * v + c * w + d * x
    two = a * v + b * u + c * x + d * w
    divisor = (r * r - s * s) * q
    return (one * r - two * s) / divisor, (two * r - one * s) / divisor


def root_seed(root: complex, seed: complex, body: complex, degree: int) -> complex:
    """Return root * seed / (degree * body), rounding only the two final ratios."""
    (a, b, c, d, e, f), q = integers(
        (root.real, root.imag, seed.real, seed.imag, body.real, body.imag)
    )
    x, y = a * c - b * d, a * d + b * c
    den = q * degree * (e * e + f * f)
    return complex((x * e + y * f) / den, (y * e - x * f) / den)
