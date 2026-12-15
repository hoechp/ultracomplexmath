"""Independent forward signals, a nuisance parameter and an unused observation."""

import math

import pytest

from examples.measurement_plan import Setting, design, fit_offset, response, transfer

np = pytest.importorskip("numpy")
from examples.measurement_data import CONTROL, other_solution, reading, validate  # noqa: E402


@pytest.fixture(scope="module")
def plan():
    return design()


def test_rank_observations_before_simulating(plan):
    assert plan.fit == ((400, 0, "s"), (700, 60, "s"))
    assert len(set(plan.fit).union(c.setting for c in plan.checks)) == 130
    assert len(plan.checks) == 128
    assert plan.thickness_sd == pytest.approx(0.00323698425)
    top, runner_up = plan.checks[:2]
    control = next(row for row in plan.checks if row.setting == CONTROL)
    assert top.setting == (500, 60, "s") and runner_up.setting == (525, 60, "s")
    assert [top.score, runner_up.score, control.score] == pytest.approx(
        [3.11907, 3.0931625, 0.11272], abs=1e-5
    )
    assert all(c.score >= d.score for c, d in zip(plan.checks[:-1], plan.checks[1:], strict=True))


@pytest.mark.parametrize(
    "setting",
    [Setting(400, 0, "s"), Setting(700, 60, "s"), Setting(500, 60, "s"), Setting(475, 45, "p")],
)
def test_three_forward_calculations_and_two_independent_tangents(setting):
    for first in (0.9, 1, 1.1, 5.37537):
        actual = response(setting, first)
        expected = reading(setting, first, 1, 0)
        assert abs(actual.real - expected) < 1e-14
        assert abs(transfer(setting, first) - expected) < 1e-14
        h = 1e-5
        for da, dc in ((1, 0), (0, 1)):
            ref = (
                reading(setting, first + h * da, 1 + h * dc, 0)
                - reading(setting, first - h * da, 1 - h * dc, 0)
            ) / (2 * h)
            assert response(setting, first, direction=(da, dc)).eps == pytest.approx(ref, abs=1e-10)


def test_offset_alias_and_out_of_band_inputs(plan):
    a, b = other_solution(plan)
    assert a == pytest.approx(5.37537391942515, abs=1e-12)
    assert b == pytest.approx(0.00200137655445, abs=1e-12)
    values = [reading(s, 1.05, 1, 0.001) for s in plan.fit]
    assert fit_offset(plan, *values) == pytest.approx((1.05, 0.001), abs=1e-14)
    for s, v in zip(plan.fit, values, strict=True):
        assert abs(reading(s, a, 1, b) - v) < 2e-15
    assert abs(reading(CONTROL, 1.05, 1, 0.001) - reading(CONTROL, a, 1, b)) > 12 * plan.sigma
    for target in [math.nan, math.inf, 1, -1]:
        with pytest.raises(ValueError, match="outside"):
            fit_offset(plan, 0, target)


def test_unseen_observation_and_false_alarm_rates(plan):
    nominal = validate(plan, 1, seed=63124)
    shifted = validate(plan, 1.01, seed=63125)
    for row in nominal["checks"]:
        assert abs(row["noiseless"]) < 1e-10
        assert 350 < row["flagged"] < 570
    control, chosen = shifted["checks"]
    assert abs(control["noiseless"]) < 0.1
    assert 350 < control["flagged"] < 600
    assert chosen["noiseless"] == pytest.approx(3.0833361, abs=1e-6)
    assert 8200 < chosen["flagged"] < 8900
    assert shifted["first_fit"] == pytest.approx(0.99877512, abs=1e-7)
