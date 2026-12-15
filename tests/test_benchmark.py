"""Time is observational. Correctness and the number of solves are testable."""

from unittest.mock import patch

import pytest

from tools import benchmark
from ultracomplexmath import linalg


@pytest.mark.parametrize("size", [2, 4, 8])
@pytest.mark.parametrize("condition", [1, 10_000])
def test_comparable_outputs_and_cost_model(size, condition):
    data = benchmark.model(size, condition, False)
    packed = benchmark.model(size, condition, True)
    with patch.object(linalg, "_factor_complex", wraps=linalg._factor_complex) as factor:
        with patch.object(
            linalg._ComplexLU, "solve", autospec=True, side_effect=linalg._ComplexLU.solve
        ) as solve:
            channels = benchmark.paired_solve(*packed)
            assert factor.call_count == 1
            assert solve.call_count == 3
    explicit = benchmark.explicit_solve(*data)
    for result in (channels, explicit):
        assert len(result) == 3 and all(len(v) == size for v in result)
        benchmark.audit(data, result, condition)
    explicit[2][0] += 1e-3
    with pytest.raises(ArithmeticError):
        benchmark.audit(data, explicit, condition)
