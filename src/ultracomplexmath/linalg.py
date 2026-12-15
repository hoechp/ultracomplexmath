"""Solve square systems over Ultra by reducing to complex channel systems."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

from .core import Channel, NonFiniteError, Scalar, Ultra, _finite


class SingularSystemError(ArithmeticError):
    """No unique solution, or a pivot is numerically singular at the given tolerance."""


class InconsistentSystemError(ArithmeticError):
    """No solution satisfies all equations at the requested tolerance."""


@dataclass(frozen=True)
class RealSolution:
    particular: tuple[float, ...]
    basis: tuple[tuple[float, ...], ...]

    def at(self, *parameters: float) -> tuple[float, ...]:
        if len(parameters) != len(self.basis):
            raise ValueError("One real parameter is required per free direction")
        return tuple(
            x + sum(t * v[i] for t, v in zip(parameters, self.basis, strict=True))
            for i, x in enumerate(self.particular)
        )


def real_solution(
    matrix: Sequence[Sequence[float]], rhs: Sequence[float], *, rtol: float = 1e-12
) -> RealSolution:
    """Row- and column-scaled RREF, including rectangular, inconsistent and singular systems."""
    if not math.isfinite(rtol) or rtol < 0:
        raise ValueError("rtol must be finite and nonnegative")
    if not matrix or not matrix[0] or len(matrix) != len(rhs):
        raise ValueError("Expected nonempty matrix and matching rhs")
    n = len(matrix[0])
    if any(len(row) != n for row in matrix):
        raise ValueError("Ragged matrix")
    rows = []
    for row, b in zip(matrix, rhs, strict=True):
        if not all(math.isfinite(v) for v in (*row, b)):
            raise ValueError("Coefficients must be finite")
        norm = max(map(abs, row)) or abs(b) or 1.0
        rows.append([v / norm for v in (*row, b)])
    if not all(math.isfinite(v) for row in rows for v in row):
        raise NonFiniteError("Row scaling exceeded finite arithmetic")
    # Row equilibration can hide a well determined column when a nilpotent
    # coefficient is large. Solve for y[j] = scale[j] * x[j].
    scales = [
        max(map(abs, column)) or 1.0 for column in zip(*(row[:-1] for row in rows), strict=True)
    ]
    for row in rows:
        for j, s in enumerate(scales):
            row[j] /= s
    pivots: list[int] = []
    for col in range(n):
        rank = len(pivots)
        if rank == len(rows):
            break
        p = max(range(rank, len(rows)), key=lambda i: abs(rows[i][col]))
        if abs(rows[p][col]) <= rtol:
            continue
        rows[rank], rows[p] = rows[p], rows[rank]
        pivot = rows[rank][col]
        rows[rank] = [v / pivot for v in rows[rank]]
        for i, row in enumerate(rows):
            if i != rank:
                factor = row[col]
                rows[i] = [a - factor * b for a, b in zip(row, rows[rank], strict=True)]
        pivots.append(col)
    if not all(math.isfinite(v) for row in rows for v in row):
        raise NonFiniteError("Row reduction exceeded finite arithmetic")
    if any(max(map(abs, row[:-1])) <= rtol and abs(row[-1]) > rtol for row in rows):
        raise InconsistentSystemError("Contradictory equations")
    particular = [0.0] * n
    for i, col in enumerate(pivots):
        particular[col] = rows[i][-1] / scales[col]
    basis = []
    for free in sorted(set(range(n)) - set(pivots)):
        direction = [0.0] * n
        direction[free] = 1.0
        for i, col in enumerate(pivots):
            direction[col] = -rows[i][free] * scales[free] / scales[col]
        basis.append(tuple(direction))
    # Check every direction in the original coordinates. A failed
    # rank decision must not be returned as an affine family.
    for values, homogeneous in [(tuple(particular), False), *((v, True) for v in basis)]:
        if not all(map(math.isfinite, values)):
            raise NonFiniteError("Unscaled solution exceeds binary64")
        for source, target in zip(matrix, rhs, strict=True):
            terms = [c * x for c, x in zip(source, values, strict=True)]
            if not homogeneous:
                terms.append(-target)
            error = abs(math.fsum(terms))
            bound = max(map(abs, terms)) * max(rtol, 32 * math.ulp(1.0)) * len(terms)
            if error > bound:
                raise SingularSystemError(
                    f"Unresolved rank at rtol={rtol}, residual {error} exceeds {bound}"
                )
    return RealSolution(tuple(particular), tuple(basis))


@dataclass(frozen=True)
class LinearSolution:
    particular: tuple[Ultra, ...]
    basis: tuple[tuple[Ultra, ...], ...]

    def at(self, *parameters: float) -> tuple[Ultra, ...]:
        if len(parameters) != len(self.basis):
            raise ValueError("One real parameter is required per free direction")
        return tuple(
            x + sum((t * v[i] for t, v in zip(parameters, self.basis, strict=True)), Ultra())
            for i, x in enumerate(self.particular)
        )


def solution_space(
    matrix: Sequence[Sequence[Scalar]],
    rhs: Sequence[Scalar],
    *,
    basis_indices: Sequence[int] = tuple(range(8)),
    rtol: float = 1e-12,
) -> LinearSolution:
    """All solutions, parametrized over R; works even for zero-divisor pivots.

    Restrict unknowns to a subalgebra with (0,2), (0,1) or (0,4) for
    complex, split-complex or dual systems respectively. Equations always
    enforce every Ultra component, so restrictions cannot discard constraints.
    """
    if not matrix or not matrix[0] or len(matrix) != len(rhs):
        raise ValueError("Invalid dimensions")
    n, indices = len(matrix[0]), tuple(basis_indices)
    if (
        not indices
        or len(set(indices)) != len(indices)
        or any(type(i) is not int or i not in range(8) for i in indices)
    ):
        raise ValueError("Invalid basis indices")
    if (
        n == 1
        and len(matrix) == 1
        and len(indices) == 8
        and Ultra.coerce(matrix[0][0]).is_invertible
    ):
        return LinearSolution(solve(matrix, rhs, rtol=rtol), ())
    rows: list[list[float]] = []
    values: list[float] = []
    for row, b in zip(matrix, rhs, strict=True):
        if len(row) != n:
            raise ValueError("Ragged matrix")
        products = [Ultra.coerce(a) * Ultra.unit(i) for a in row for i in indices]
        rows.extend([[p.coefficients[k] for p in products] for k in range(8)])
        values.extend(Ultra.coerce(b).coefficients)
    result = real_solution(rows, values, rtol=rtol)

    def decode(coefficients: tuple[float, ...]) -> tuple[Ultra, ...]:
        return tuple(
            sum(
                (
                    Ultra.unit(index) * coefficients[col * len(indices) + k]
                    for k, index in enumerate(indices)
                ),
                Ultra(),
            )
            for col in range(n)
        )

    return LinearSolution(decode(result.particular), tuple(decode(v) for v in result.basis))


@dataclass
class _ComplexLU:
    rows: list[list[complex]]
    order: list[int]

    def solve(self, rhs: list[complex]) -> list[complex]:
        values = [rhs[i] for i in self.order]
        n = len(values)
        for col in range(n):
            for row in range(col + 1, n):
                values[row] = _finite(values[row] - self.rows[row][col] * values[col])
        for row in reversed(range(n)):
            residual = values[row] - sum(self.rows[row][k] * values[k] for k in range(row + 1, n))
            values[row] = _finite(residual / self.rows[row][row])
        return values


def _factor_complex(a: list[list[complex]], rtol: float) -> _ComplexLU:
    n = len(a)
    rows = [row.copy() for row in a]
    order = list(range(n))
    scales = [max(map(abs, row)) for row in a]
    if any(scale == 0 for scale in scales):
        raise SingularSystemError("Zero row in body matrix")
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(rows[r][col]) / scales[r])
        if abs(rows[pivot][col]) <= rtol * scales[pivot]:
            raise SingularSystemError(f"Body matrix singular at column {col}; rtol={rtol}")
        rows[col], rows[pivot] = rows[pivot], rows[col]
        order[col], order[pivot] = order[pivot], order[col]
        scales[col], scales[pivot] = scales[pivot], scales[col]
        for row in range(col + 1, n):
            ratio = rows[row][col] / rows[col][col]
            rows[row][col] = _finite(ratio)
            for k in range(col + 1, n):
                rows[row][k] = _finite(rows[row][k] - ratio * rows[col][k])
    return _ComplexLU(rows, order)


def solve_channels(
    matrix: Sequence[Sequence[Scalar]], rhs: Sequence[Scalar], *, rtol: float = 1e-12
) -> tuple[tuple[Channel, Channel], ...]:
    """Keep the two (body, variation) pairs per unknown before recombination.

    Solve A*x=b for a nonempty square matrix with invertible body channels.

    A pivot of magnitude at most rtol times its original row maximum
    raises SingularSystemError. This dimensionless threshold must be finite
    and nonnegative. It does not bound the error in a small component.
    Positive and negative channels retain their own variations.
    """
    if not math.isfinite(rtol) or rtol < 0:
        raise ValueError("rtol must be finite and nonnegative")
    n = len(rhs)
    if n == 0 or len(matrix) != n or any(len(row) != n for row in matrix):
        raise ValueError("Expected a nonempty square matrix and matching right-hand side")
    a = [[Ultra.coerce(value).channels() for value in row] for row in matrix]
    b = [Ultra.coerce(value).channels() for value in rhs]
    solutions: list[list[Channel]] = []
    previous_body: list[list[complex]] | None = None
    previous_rhs: list[complex] | None = None
    factor: _ComplexLU | None = None
    x: list[complex] = []
    for channel in range(2):
        body = [[value[channel][0] for value in row] for row in a]
        tangent = [[value[channel][1] for value in row] for row in a]
        try:
            body_rhs = [value[channel][0] for value in b]
            if factor is None or body != previous_body:
                factor = _factor_complex(body, rtol)
                x = factor.solve(body_rhs)
            elif body_rhs != previous_rhs:
                x = factor.solve(body_rhs)
            previous_body, previous_rhs = body, body_rhs
            residual = [
                value[channel][1] - sum(t * z for t, z in zip(row, x, strict=True))
                for value, row in zip(b, tangent, strict=True)
            ]
            dx = factor.solve(residual)
        except SingularSystemError as error:
            raise SingularSystemError(f"{'+' if channel == 0 else '-'} channel: {error}") from error
        solutions.append(list(zip(x, dx, strict=True)))
    return tuple(zip(solutions[0], solutions[1], strict=True))


def _central_body(a: list[list[Ultra]], b: list[Ultra], rtol: float) -> tuple[Ultra, ...]:
    """Four complex blocks share one body LU. Only the seeds may mix modes."""
    lu = _factor_complex([[complex(v.real, v.i) for v in row] for row in a], rtol)
    base = lu.solve([complex(v.real, v.i) for v in b])
    odd = [complex(v.j, v.ij) for v in b]
    split = lu.solve(odd) if any(odd) else odd
    x = [Ultra(z.real, w.real, z.imag, w.imag) for z, w in zip(base, split, strict=True)]
    residual = []
    for row, rhs in zip(a, b, strict=True):
        terms = [v.tangent * u for v, u in zip(row, x, strict=True) if v.tangent]
        residual.append(
            Ultra(
                *(
                    math.fsum([rhs.coefficients[k + 4], *(-v.coefficients[k] for v in terms)])
                    for k in range(4)
                )
            )
        )
    tangent = lu.solve([complex(v.real, v.i) for v in residual])
    odd_tangent = lu.solve([complex(v.j, v.ij) for v in residual])
    return tuple(
        value.with_tangent(Ultra(z.real, w.real, z.imag, w.imag))
        for value, z, w in zip(x, tangent, odd_tangent, strict=True)
    )


def solve(
    matrix: Sequence[Sequence[Scalar]], rhs: Sequence[Scalar], *, rtol: float = 1e-12
) -> tuple[Ultra, ...]:
    """Solve A*x=b for a nonempty square matrix with invertible body channels.

    For order one use direct division and test invertibility exactly.
    Otherwise a pivot of magnitude at most rtol times its original row
    maximum raises SingularSystemError. The finite nonnegative threshold
    is dimensionless. Use solution_space for free directions and
    solve_channels to retain separate channel variations.
    """
    if not math.isfinite(rtol) or rtol < 0:
        raise ValueError("rtol must be finite and nonnegative")
    n = len(rhs)
    if n == 0 or len(matrix) != n or any(len(row) != n for row in matrix):
        raise ValueError("Expected a nonempty square matrix and matching right-hand side")
    a = [[Ultra.coerce(v) for v in row] for row in matrix]
    b = [Ultra.coerce(v) for v in rhs]
    if n == 1:
        if not a[0][0].is_invertible:
            raise SingularSystemError("A scalar coefficient has a zero body channel")
        return (b[0] / a[0][0],)
    if all(not v.j and not v.ij for row in a for v in row):
        return _central_body(a, b, rtol)
    x = tuple(Ultra.from_channels(p, m) for p, m in solve_channels(a, b, rtol=rtol))
    # Check residuals in the coefficient basis. A component that was lost
    # during splitting can remain visible even when both channel tests pass.
    residual = []
    refine = False
    for row, target in zip(a, b, strict=True):
        terms = [v * u for v, u in zip(row, x, strict=True)]
        errors = []
        for k, r in enumerate(target):
            products = [v.coefficients[k] for v in terms]
            e = math.fsum([r, *(-c for c in products)])
            errors.append(e)
            if abs(e) > max(abs(r), *map(abs, products)) * 32 * math.ulp(1.0):
                refine = True
        residual.append(Ultra(*errors))
    if not refine:
        return x
    correction = solve_channels(a, residual, rtol=rtol)
    return tuple(v + Ultra.from_channels(*parts) for v, parts in zip(x, correction, strict=True))
