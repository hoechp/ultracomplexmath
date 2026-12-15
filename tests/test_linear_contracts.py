"""Independent coefficient, channel and multi-RHS linear system checks."""

from unittest.mock import patch

import pytest

import ultracomplexmath.exact_linalg as exact
from examples.impact_models import impedance_channels, impedance_reference
from ultracomplexmath import (
    EPS,
    ONE,
    QEPS,
    QI,
    QJ,
    QONE,
    ZERO,
    ExactMatrix,
    ExactPolynomial,
    ExactUltra,
    I,
    J,
    SingularSystemError,
    Ultra,
    solution_space,
    solve,
)
from ultracomplexmath.linalg import real_solution


@pytest.mark.parametrize("index", [1, 3, 5, 7])
@pytest.mark.parametrize("n", [1, 2, 4, 8])
def test_identity_returns_even_the_smallest_odd_coefficients(n, index):
    x = ONE + I + EPS + I * EPS + Ultra.unit(index) * 1e-20
    a = [[int(i == j) for j in range(n)] for i in range(n)]
    assert solve(a, [x] * n) == (x,) * n


def test_complex_body_with_two_tangent_matrices():
    x, y = ONE + 1e-90 * J, I + 1e-100 * EPS * J
    a = [[I + EPS * J, 0], [0, I]]
    b = [a[0][0] * x, I * y]
    assert solve(a, b) == (x, y)


@pytest.mark.parametrize("b", [ZERO, ONE])
def test_solution_space_rescales_large_tangent(b):
    a = 1 + 1e15 * EPS
    s = solution_space([[a]], [b])
    assert not s.basis and s.particular == (b / a,)
    matrix = [[a, 0], [0, 2]]
    t = solution_space(matrix, [b, 2])
    assert not t.basis and t.particular[0].isclose(b / a) and t.particular[1] == ONE


def test_unequal_columns_and_free_direction():
    s = real_solution([[1, 1e-20, 2], [0, 1e-20, 0]], [3, 1])
    assert s.particular == pytest.approx((2, 1e20, 0))
    assert len(s.basis) == 1
    assert s.basis[0] == pytest.approx((-2, 0, 1))


def test_one_exact_reduction_with_only_zero_divisor_pivots():
    p = (QONE + QJ) / 2
    m = QONE - p
    a = ExactMatrix([[p, m], [m, p]])
    b = ExactMatrix([[1, QI, QJ], [QEPS, QI * QJ, 2]])
    with patch.object(exact, "_reduce", wraps=exact._reduce) as reduce:
        inv = a.inverse()
        reduce.assert_called_once()
    assert a @ inv == inv @ a == ExactMatrix.identity(2)
    assert a @ a.solve_many(b) == b
    with pytest.raises(SingularSystemError):
        ExactMatrix([[p]]).inverse()


def test_hermite_uses_one_real_matrix_for_eight_rhs():
    nodes = [0, 1, 2]
    values = [ExactUltra(*range(i, i + 8)) for i in nodes]
    with patch.object(exact, "_reduce", wraps=exact._reduce) as reduce:
        poly = ExactPolynomial.hermite(nodes, values, values[::-1])
        reduce.assert_called_once()
        rows, n = reduce.call_args.args
        assert len(rows) == n == 6 and len(rows[0]) == 14
    assert [poly(x) for x in nodes] == values
    assert [poly.derivative()(x) for x in nodes] == values[::-1]


def test_two_separate_impedance_sensitivities():
    for frequency in [*(10 ** (-2 + i / 8) for i in range(65)), 1e9]:
        (z, u), (duplicate, v) = impedance_channels(frequency)
        assert duplicate == z
        assert (z, u, v) == pytest.approx(impedance_reference(frequency), rel=2e-11, abs=0)
