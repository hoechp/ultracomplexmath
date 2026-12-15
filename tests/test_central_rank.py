"""Cross-check a compressed rank profile without changing the existing block APIs."""

from itertools import product

import pytest

from examples import central_rank
from examples.central_rank import jordan_count, rank_profile
from examples.moment_ranks import equal_even_power_rank, moment_band_rank
from examples.novelty_models import first_power_rank
from tools.central_rank_probe import check, graded_columns, ranks


def test_independent_monomial_grid():
    counts = check()["counts"]
    assert counts["graded_blocks"] == 702
    assert counts["prime_field_cases"] == 783


def test_rectangular_and_empty_cases():
    profile = rank_profile(4, 8, 3, 2)
    assert list(profile.indices) == [7, 8, 9, 10, 11]
    assert [profile.at(k) for k in profile.indices] == [1, 2, 2, 2, 1]
    assert list(profile.deficient) == [9]
    assert profile.rho == 2 and profile.loss == 1 and profile.total == 8
    for k in (6, 12):
        with pytest.raises(ValueError):
            profile.at(k)
    blank = rank_profile(2, 3, 4, 1)
    assert not blank.indices and not blank.deficient
    assert blank.total == blank.loss == 0
    assert rank_profile(2, 3, 0, 10**40).total == 6
    assert rank_profile(1, 1, 0, 1).total == 1


def test_field_dependence_at_the_same_parameters():
    columns = graded_columns(3, 3, {(0, 1): 1, (1, 0): 1}, 2)
    assert ranks(columns, 4) == [1, 2, 1]
    assert ranks(columns, 4, prime=3) == [1, 1, 1]
    assert rank_profile(3, 3, 1, 2).total == 4


def test_long_symbol_criterion():
    for m in range(1, 10):
        for n in range(m, 28):
            for d, p in product(range(m - 1, m + 4), range(1, 6)):
                profile = rank_profile(m, n, d, p)
                span = m + n - d * p
                assert bool(profile.deficient) == (2 * p + 2 <= span <= 2 * m - 2)
                if span >= 2:
                    a = min(m, span // 2)
                    b = min(m, span - a)
                    assert profile.rho == moment_band_rank(a, b, d, p, m - b)


def test_one_window_even_for_enormous_dimensions(monkeypatch):
    calls = []

    def count(*args):
        calls.append(args)
        return moment_band_rank(*args)

    monkeypatch.setattr(central_rank, "moment_band_rank", count)
    m = 10**30 + 1
    n = m + 2
    degree = 10**25 + 1
    profile = rank_profile(m, n, degree, 5)
    assert len(calls) == 1
    assert profile.at(5 * degree + 1) == profile.at(m + n - 1) == 1
    assert profile.total + profile.loss == (profile.span**2) // 4
    first = rank_profile(m, n, degree, 1)
    assert first.total == first_power_rank(m, n, degree)
    even = rank_profile(m, m, degree, 4)
    assert even.total == equal_even_power_rank(m, degree, 4)
    assert len(calls) == 3
    assert rank_profile(2, 10**50, 2, 4).total == 2 * (10**50 - 8)
    assert len(calls) == 3


def test_jordan_counts_recover_all_dimensions():
    for m in range(1, 7):
        for n in range(m, 11):
            for degree in range(1, 6):
                sizes = range(1, 2 + (m + n - 2) // degree)
                counts = [jordan_count(m, n, degree, size) for size in sizes]
                assert min(counts) >= 0
                assert sum(size * c for size, c in zip(sizes, counts, strict=True)) == m * n
    with pytest.raises(ValueError):
        jordan_count(2, 2, 0, 1)


@pytest.mark.parametrize("args", [(0, 1, 1, 1), (3, 2, 1, 1), (1, 2, -1, 1), (1, 2, 3, 0)])
def test_bad_shapes(args):
    with pytest.raises(ValueError):
        rank_profile(*args)


def test_no_boolean_or_float_indices():
    with pytest.raises(TypeError):
        rank_profile(2, 2, 1, True)
    with pytest.raises(TypeError):
        rank_profile(2, 2, 1, 1).at(2.0)
