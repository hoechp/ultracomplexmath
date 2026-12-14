"""The observation is deliberately less informative than the algebraic state."""

import cmath
import math
from fractions import Fraction as F

import pytest

from examples.focus_readout import Ellipse, from_analyzers, light, observe
from examples.loop_model import PATHS, START, ZETA, D, exact_step, position, wave, wave_turns
from ultracomplexmath import QEPS, QI, QJ, QONE, ExactStokes


@pytest.mark.parametrize("name", PATHS)
def test_four_distinct_returns_but_only_two_focus_positions(name):
    z, w = exact_step(name, F(1))
    assert all(START.coefficients)
    assert z == ZETA and w == START * PATHS[name].factor
    assert w**2 == START**2 == ZETA - QJ + D * QEPS
    assert set((w**2).square_roots().representatives()) == {
        p.factor * START for p in PATHS.values()
    }
    assert position(START) == (5 * QONE - 8 * QEPS) / 25
    assert position(w) == (QONE - position(START) if name in ("left", "right") else position(START))


def test_optical_contrasts_and_first_variation():
    u, v = ZETA + QEPS * D, QI
    jones = ((1 + QJ) * u + (1 - QJ) * v) / 2
    stokes = ExactStokes.from_jones(jones)
    q = 3 * QONE / 4 + 24 * QI / 25 + 5 * QEPS / 4
    assert q * q == stokes.s1 + QI * stokes.s2
    measured = observe(light(), complex(ZETA.real, ZETA.i))
    marked = measured.follow(1 + 0j)
    assert marked == pytest.approx(0.75 + 0.96j)
    assert measured.major == pytest.approx(1.25)
    for gain, offset in ((2, 0), (0.5, 1.3)):
        readings = tuple(gain * x + offset for x in measured.readings)
        assert from_analyzers(readings, 1 + 0j) == pytest.approx(marked / abs(marked))

    def mark(p):
        shape = observe(light(p), complex(ZETA.real, ZETA.i))
        return (1 - shape.follow(1 + 0j).real / shape.major) / 2

    h = 1e-5
    assert (mark(h) - mark(-h)) / (2 * h) == pytest.approx(-8 / 25, rel=1e-9)
    with pytest.raises(ValueError):
        Ellipse(1, 1, 0).follow(1 + 0j)
    with pytest.raises(ValueError):
        from_analyzers((1, 1, 1), 1 + 0j)


@pytest.mark.parametrize("steps,expected", [(2, 0.2), (240, 0.8)])
def test_sampling_is_part_of_the_experiment(steps, expected):
    previous = 1 + 0j
    field = light()
    for k in range(steps + 1):
        z, _ = exact_step("right", F(k, steps))
        ellipse = observe(field, complex(z.real, z.i))
        previous = ellipse.follow(previous)
    assert (1 - previous.real / ellipse.major) / 2 == pytest.approx(expected)


def test_the_same_fixed_circle_has_four_answers_on_different_wave_slices():
    f = wave()
    for z, t, target in [
        (0, 0, (1, 0)),
        (math.pi / 2, 0, (0, 1)),
        (math.pi / 4, math.pi / 2, (1, 1)),
        (math.pi / 4, 0, (0, 0)),
    ]:
        lifted = None
        for k in range(49):
            point = 1 + cmath.exp(1j * math.tau * k / 48)
            x, y = math.asin(point.real / 3), math.asin(point.imag / 3)
            lifted = f.at(x, y, z, time=t).value.polar(previous=lifted)
            if not k:
                start = lifted
        turns = tuple(
            round((v - u) / math.tau) for v, u in zip(lifted.phases, start.phases, strict=True)
        )
        assert wave_turns(z, t) == turns == target
    with pytest.raises(ValueError, match="zero"):
        wave_turns(0, math.pi / 3)
