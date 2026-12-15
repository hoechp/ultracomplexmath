"""Independent monomial multiplication, rank profiles and consistency sweeps."""

import argparse
import json
import math
import random
from collections import Counter, defaultdict
from itertools import product

from examples.central_rank import rank_profile
from examples.moment_ranks import moment_band_rank
from examples.novelty_models import toeplitz_shape


def column_rank(columns, prime=0):
    """Sparse fraction-free elimination over Q or one of the selected prime fields."""
    pivots = {}
    for values in columns:
        col = dict(values)
        while True:
            if prime:
                col = {k: v % prime for k, v in col.items() if v % prime}
            else:
                col = {k: v for k, v in col.items() if v}
            if not col:
                break
            key = min(col)
            if key not in pivots:
                pivots[key] = col
                break
            basis = pivots[key]
            p, q = basis[key], col[key]
            common = 1 if prime else math.gcd(p, q)
            col = {
                k: (p // common) * col.get(k, 0) - (q // common) * basis.get(k, 0)
                for k in col.keys() | basis.keys()
            }
    return len(pivots)


def graded_columns(m, n, form, power):
    """Iterate bivariate multiplication on every monomial without window formulas."""
    columns = defaultdict(list)
    for i, j in product(range(m), range(n)):
        terms = {(i, j): 1}
        for _ in range(power):
            following = Counter()
            for (a, b), c in terms.items():
                for (u, v), w in form.items():
                    if a + u < m and b + v < n:
                        following[a + u, b + v] += c * w
            terms = following
            if not terms:
                break
        columns[i + j].append(terms)
    return columns


def ranks(columns, span, prime=0):
    actual = [column_rank(columns[s], prime) for s in range(max(span - 1, 0))]
    total = column_rank((col for group in columns.values() for col in group), prime)
    rho = actual[(span - 2) // 2] if actual else 0
    assert actual == [min(t, span - t, rho) for t in range(1, span)]
    assert total == sum(actual) == rho * (span - rho)
    return actual


def direct(m, n, d, p, stats):
    form = {(a, d - a): 1 for a in range(d + 1)}
    columns = graded_columns(m, n, form, p)
    span = m + n - d * p
    actual = ranks(columns, span)
    profile = rank_profile(m, n, d, p)
    assert profile.total == sum(actual)
    assert [profile.at(k) for k in profile.indices] == actual
    assert profile.loss == sum(profile.loss_at(k) for k in profile.indices)
    assert list(profile.deficient) == [k for k in profile.indices if profile.loss_at(k)]
    if actual:
        a = min(m, span // 2)
        b = min(m, span - a)
        assert profile.rho == moment_band_rank(a, b, d, p, m - b)
    for t, expected in enumerate(actual, 1):
        # A separate computation of the window dimensions from the source and target degrees.
        k = t + d * p
        rows = min(t, m, n, m + n - t)
        cols = min(k, m, n, m + n - k)
        assert moment_band_rank(rows, cols, d, p, min(d * p, max(0, k - n))) == expected
    stats["operators"] += 1
    stats["graded_blocks"] += len(actual)
    stats["empty_range"] += int(not actual)
    stats["with_loss"] += int(profile.loss > 0)
    if m <= 5 and n <= 7 and d <= 4 and p <= 4:
        for prime in (2, 3, 5):
            ranks(columns, span, prime)
            stats["prime_field_cases"] += 1


def check(*, full=False):
    if not __debug__:
        raise RuntimeError("Run without -O to retain probe assertions")
    stats = Counter()
    for m in range(1, 10 if full else 5):
        for n in range(m, 13 if full else 7):
            for d in range(m + n + 1):
                for p in range(1, 9 if full else 4):
                    direct(m, n, d, p, stats)
    direct(5, 15, 4, 3, stats)

    # Symmetry and plateau need neither equal coefficients nor characteristic zero.
    rng = random.Random(419)
    for _ in range(600 if full else 12):
        m = rng.randint(1, 11)
        n = rng.randint(m, 15)
        degree = rng.randint(0, m + n - 2)
        form = {(a, degree - a): rng.randint(-2, 2) for a in range(degree + 1)}
        columns = graded_columns(m, n, form, 1)
        for prime in (0, 2, 3, 5):
            ranks(columns, m + n - degree, prime)
            stats["other_form_field_cases"] += 1

    # Larger comparison with the existing method, not an independent rank oracle.
    rng = random.Random(419)
    for _ in range(6500 if full else 15):
        m = rng.randrange(1, 90)
        n = rng.randint(m, 160)
        p = rng.randint(1, 15)
        if m + n <= p + 1:
            continue
        d = rng.randint(1, (m + n - 2) // p)
        profile = rank_profile(m, n, d, p)
        for k in profile.indices:
            rows, cols, c = toeplitz_shape(m, n, d, p, k)
            assert profile.at(k) == moment_band_rank(rows, cols, d, p, c)
            stats["comparison_blocks"] += 1
        stats["comparison_shapes"] += 1
        stats["comparison_with_loss"] += int(profile.loss > 0)
    return dict(full=full, seed=419, counts=stats)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true")
    print(json.dumps(check(full=parser.parse_args().full), indent=2))
