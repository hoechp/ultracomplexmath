"""Research implementation of the central-window criterion in characteristic zero.

See docs/research/central-rank.md. This stays separate from the per-block
moment calculation and the package's supported numerical and exact APIs.
"""

from dataclasses import dataclass

from examples.moment_ranks import moment_band_rank
from examples.novelty_models import _integer


@dataclass(frozen=True)
class RankProfile:
    """Compressed profile with one-based block indices and degree shift L."""

    shift: int
    span: int
    capacity: int
    rho: int

    @property
    def indices(self) -> range:
        """All admissible indices, possibly empty."""
        return range(self.shift + 1, self.shift + self.span)

    @property
    def deficient(self) -> range:
        if self.rho == self.capacity:
            return range(0)
        return range(self.shift + self.rho + 1, self.shift + self.span - self.rho)

    def at(self, k: int) -> int:
        _integer("k", k, 1)
        if k not in self.indices:
            raise ValueError("Block index outside this profile")
        t = k - self.shift
        return min(self.rho, t, self.span - t)

    def loss_at(self, k: int) -> int:
        rank = self.at(k)
        t = k - self.shift
        return min(self.capacity, t, self.span - t) - rank

    @property
    def total(self) -> int:
        return self.rho * (self.span - self.rho)

    @property
    def loss(self) -> int:
        return (self.capacity - self.rho) * (self.span - self.capacity - self.rho)


def rank_profile(m: int, n: int, degree: int, power: int) -> RankProfile:
    """Ranks of multiplication by (sum x^i y^(d-i))^power modulo (x^m,y^n) over Q.

    Use m <= n. Degree zero denotes the identity, outside the nilpotent
    problem. One central moment window suffices regardless of the number
    of degrees. The long-symbol case has an elimination-free formula.
    """
    _integer("m", m, 1)
    _integer("n", n, 1)
    _integer("degree", degree)
    _integer("power", power, 1)
    if m > n:
        raise ValueError("Order the factors with m <= n")
    shift = degree * power
    span = m + n - shift
    if span < 2:
        return RankProfile(shift, span, 0, 0)
    a = min(m, span // 2)
    b = min(m, span - a)
    if b == m:
        # The central window contains a triangular minor starting at column zero.
        rho = a
    elif degree + 1 >= m:
        rho = min(a, max(power, n - shift))
    else:
        rho = moment_band_rank(a, b, degree, power, m - b)
    return RankProfile(shift, span, a, rho)


def jordan_count(m: int, n: int, degree: int, size: int) -> int:
    """Number of nilpotent Jordan blocks of a given positive size over Q."""
    _integer("degree", degree, 1)
    _integer("size", size, 1)
    current = rank_profile(m, n, degree, size).total
    following = rank_profile(m, n, degree, size + 1).total
    previous = m * n if size == 1 else rank_profile(m, n, degree, size - 1).total
    return previous - 2 * current + following
