"""Integer coordinates for exact predicates on the supplied binary floats."""

from collections.abc import Iterable


def integers(values: Iterable[float]) -> tuple[tuple[int, ...], int]:
    """Return n and d such that each input equals n[k]/d, d a power of two."""
    pairs = [v.as_integer_ratio() for v in values]
    d = max(q for _, q in pairs)
    bits = d.bit_length()
    return tuple(n << (bits - q.bit_length()) for n, q in pairs), d
