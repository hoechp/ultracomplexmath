"""Scalar microbenchmarks and a paired comparison of three complex outputs."""

from __future__ import annotations

import argparse
import json
import math
import platform
import statistics
import time
import timeit
import tracemalloc

from ultracomplexmath import EPS, ONE, Formula, J, Ultra, solve_channels
from ultracomplexmath.linalg import _factor_complex

FACTOR = 1 + 0.5j


def sample(operation, count, repeats):
    before = time.perf_counter_ns()
    result = operation()
    first = (time.perf_counter_ns() - before) / 1e9
    runs = [t / count for t in timeit.repeat(operation, number=count, repeat=repeats)]
    median = statistics.median(runs)
    tracemalloc.start()
    try:
        operation()
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    return result, {
        "first_call_s": first,
        "warm_median_s": median,
        "warm_median_absolute_deviation_s": statistics.median(abs(t - median) for t in runs),
        "peak_python_bytes_per_call": peak,
    }


def model(n, condition, packed):
    """A=(1+i/2)(I + (k-1)11ᵀ/n) + p diag(B) + q diag(C), b fixed."""
    strength = (condition - 1) / n
    b = [complex(k + 1, 1 - k) for k in range(n)]
    B = [complex(k + 1, -1) / n for k in range(n)]
    C = [complex(-1, n - k) / n for k in range(n)]
    if packed:
        p = EPS * ((ONE + J) / 2)
        q = EPS * ((ONE - J) / 2)
        matrix = [
            [Ultra.coerce(FACTOR * (strength + (row == column))) for column in range(n)]
            for row in range(n)
        ]
        for k in range(n):
            matrix[k][k] += p * B[k] + q * C[k]
        return matrix, list(map(Ultra.coerce, b))
    rows = [[FACTOR * (strength + (row == column)) for column in range(n)] for row in range(n)]
    return rows, b, B, C


def paired_solve(matrix, b):
    rows = solve_channels(matrix, b)
    return tuple([row[j][k] for row in rows] for j, k in ((0, 0), (0, 1), (1, 1)))


def explicit_solve(matrix, b, B, C):
    lu = _factor_complex(matrix, 1e-12)
    values = lu.solve(b)
    return values, *(
        lu.solve([-d * x for d, x in zip(direction, values, strict=True)]) for direction in (B, C)
    )


def closed_form(condition, b, B, C):
    # The matrix has eigenvalue FACTOR*k on the all-ones vector and FACTOR
    # on its orthogonal complement. No pivoting or code from the solver.
    def inverse(rhs):
        correction = (1 - 1 / condition) * sum(rhs) / len(rhs)
        return [(x - correction) / FACTOR for x in rhs]

    values = inverse(b)
    return values, *(
        inverse([-d * x for d, x in zip(direction, values, strict=True)]) for direction in (B, C)
    )


def audit(data, answer, condition):
    matrix, b, B, C = data
    values = answer[0]
    reference = closed_form(condition, b, B, C)
    errors, residuals = [], []
    for vector, target, derivative in zip(answer, reference, ([0] * len(b), B, C), strict=True):
        errors.append(max(abs(x - y) for x, y in zip(vector, target, strict=True)))
        residuals.append(
            max(
                abs(
                    sum(a * x for a, x in zip(row, vector, strict=True))
                    + derivative[k] * values[k]
                    - (b[k] if vector is values else 0)
                )
                for k, row in enumerate(matrix)
            )
        )
    limit = 100 * math.ulp(1.0) * condition * len(b) ** 2
    if not all(math.isfinite(x) and x <= limit for x in errors + residuals):
        raise ArithmeticError(f"Outside the common error budget: {errors}, {residuals}")
    return {"limit": limit, "max_abs_errors": errors, "max_abs_residuals": residuals}


def comparison(n, condition, count, repeats):
    report = {
        "dimension": n,
        "condition_2": condition,
        "complex_factorizations": 1,
        "complex_rhs": 3,
    }
    for name, packed, solve in (
        ("explicit", False, explicit_solve),
        ("channels", True, paired_solve),
    ):
        data, construction = sample(
            lambda packed=packed: model(n, condition, packed), count, repeats
        )
        solution, solution_cost = sample(
            lambda solve=solve, data=data: solve(*data), count, repeats
        )
        if not packed:
            standard = data
        report[name] = {
            "construction": construction,
            "solve": solution_cost,
            **audit(standard, solution, condition),
        }
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations", type=int, default=1000)
    parser.add_argument("--repeats", type=int, default=7)
    parser.add_argument(
        "--systems", action="store_true", help="compare explicit and channel derivatives"
    )
    args = parser.parse_args()
    if args.iterations < 1 or args.repeats < 1:
        parser.error("iterations and repeats must be positive")
    result = {
        "python": platform.python_version(),
        "platform": platform.system(),
        "iterations": args.iterations,
        "repeats": args.repeats,
    }
    if args.systems:
        result["systems"] = [
            comparison(n, k, args.iterations, args.repeats) for n in (2, 4, 8) for k in (1, 10_000)
        ]
    else:
        value = Ultra(2, 0.1, 0.2, 0.1, 0.2, 0.1, 0.1, 0.1)
        formula = Formula("exp(x)+sin(x)")
        operations = {
            "multiply": lambda: value * value,
            "inverse": value.inverse,
            "exp": value.exp,
            "log": value.log,
            "formula": lambda: formula({"x": value}),
        }
        costs = {
            name: sample(fn, args.iterations, args.repeats)[1] for name, fn in operations.items()
        }
        result["seconds_per_operation"] = {n: cost["warm_median_s"] for n, cost in costs.items()}
        result["samples"] = costs
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
