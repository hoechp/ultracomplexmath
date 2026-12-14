"""Contracts shared by the explicit and historical expression languages."""

import json
import math
import subprocess
import sys

import pytest

from ultracomplexmath import (
    QONE,
    ZERO,
    Binary,
    Calculation,
    DomainError,
    ExactUltra,
    ExpressionError,
    SimpleCalculation,
    Ultra,
    evaluate,
    evaluate_exact,
)


@pytest.mark.parametrize("operation", ["round", "floor", "ceil"])
def test_rounding_needs_explicit_real_projection(operation):
    for k in range(1, 8):
        with pytest.raises(ExpressionError):
            evaluate(f"{operation}(u)", {"u": Ultra.unit(k)})
        assert evaluate(f"{operation}(re(u))", {"u": Ultra.unit(k)}) == ZERO


@pytest.mark.parametrize("half", [-1.5, -0.5, 0.5, 1.5])
def test_nearest_with_ties_to_positive_infinity(half):
    assert evaluate("round(x)", {"x": math.nextafter(half, -math.inf)}) == Ultra(math.floor(half))
    for value in (half, math.nextafter(half, math.inf)):
        assert evaluate("round(x)", {"x": value}) == Ultra(math.ceil(half))


@pytest.mark.parametrize("expression", ["i²³", "i³ ²", "i^10001", "i^-10001"])
def test_each_parser_rejects_ambiguous_or_oversized_exponents(expression):
    for run in (
        evaluate,
        evaluate_exact,
        lambda s: Calculation(s).result(),
        lambda s: SimpleCalculation(s).result(),
    ):
        with pytest.raises(ExpressionError):
            run(expression)


@pytest.mark.parametrize("unit", ["i", "j", "eps", "π", "î", "Ê", "ε", "𝑖"])
def test_reserved_constants_cannot_be_overridden(unit):
    for run in (
        evaluate,
        evaluate_exact,
        lambda s, x: Calculation(s).result(x),
        lambda s, x: SimpleCalculation(s).result(x),
    ):
        with pytest.raises(ExpressionError):
            run("i*i", {unit: 2})


def test_simple_square_root_stays_in_the_selected_plane():
    with pytest.raises(DomainError):
        SimpleCalculation("sqrt(-1e-26)").result(kind=Binary)


def _cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "ultracomplexmath", "--json", *args],
        text=True,
        capture_output=True,
        check=False,
    )


def test_failed_sheet_cannot_leave_truncated_json():
    p = _cli("--roots", "2", "1e-310+1e308*eps")
    assert p.returncode == 2 and p.stdout == "" and "error" in p.stderr.lower()
    p = _cli("--", "-i")
    assert p.returncode == 0 and json.loads(p.stdout)[2] == -1


@pytest.mark.parametrize("version", [True, False, 1.0, "1", None])
def test_json_schema_version_is_an_integer(version):
    doc = json.loads(QONE.to_json())
    doc["version"] = version
    with pytest.raises(ValueError):
        ExactUltra.from_json(json.dumps(doc))
