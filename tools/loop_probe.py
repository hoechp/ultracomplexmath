"""Reproduce the loop, sampling and optical checks with python -m tools.loop_probe."""

from __future__ import annotations

import json
import math
from fractions import Fraction as F
from itertools import product

from examples.focus_readout import from_analyzers, light, observe
from examples.loop_model import PATHS, START, STEPS, D, exact_step, position, wave
from ultracomplexmath import QEPS, QJ


def dot(x: complex, y: complex) -> float:
    return (x * y.conjugate()).real


def check() -> dict[str, object]:
    field = light()
    scalar = wave()
    delta = F(1, 64)
    corners = list(product((-delta, delta), repeat=3))
    assert (
        max((2 * (x - y)) ** 2 + (4 * d - 2 * (x + y)) ** 2 for x, y, d in corners)
        == (8 * delta) ** 2
    )
    checks = 0
    worst = 0.0
    summary = {}
    for name, preset in PATHS.items():
        prev = None
        previous = 1 + 0j
        old = []
        gap = math.inf
        for k in range(STEPS + 1):
            z, root = exact_step(name, F(k, STEPS))
            assert root * root == z - QJ + D * QEPS
            a2 = root.real**2 + root.i**2
            p2 = (root.real + root.j) ** 2 + (root.i + root.ij) ** 2
            m2 = (root.real - root.j) ** 2 + (root.i - root.ij) ** 2
            if k < STEPS:
                r = F(preset.speed_bound, STEPS)
                assert (2 * r) ** 2 < a2
                h = r * (1 + 1 / a2)
                assert 100 * h * h < min(p2, m2) and min(p2, m2) > F(1, 8)
            assert (z.real**2 + z.i**2 - 1) ** 2 + 4 * z.i**2 == (p2 * m2) ** 2 > F(1, 16)
            gap = min(gap, float(p2 * m2))
            value = complex(z.real, z.i)
            sample = scalar.at(math.asin(value.real / 3), math.asin(value.imag / 3), 0, time=0)
            prev = sample.value.polar(previous=prev)
            numeric = prev.root()
            error = max(abs(x - y) for x, y in zip(numeric, root.approximate(), strict=True))
            assert error < 3e-13
            worst = max(worst, error)
            shape = observe(field, value)
            previous = shape.follow(previous)
            plus = complex(root.real + root.j, root.i + root.ij)
            minus = complex(root.real - root.j, root.i - root.ij)
            q = plus * minus.conjugate()
            assert abs(q - previous) < 1e-12
            assert abs((1 - previous.real / shape.major) / 2 - float(position(root).real)) < 1e-12
            candidates = []
            for dx, dy, dd in corners:
                x, y, d = shape.readings
                measured = (x + float(dx), y + float(dy), d + float(dd))
                axis = from_analyzers(measured, old[0] if old else 1 + 0j)
                assert dot(axis, q) > 0
                for earlier in old:
                    assert dot(earlier, axis) > 0
                    checks += 1
                candidates.append(axis)
            old = candidates
            if k == 0:
                first = prev
                assert root == START
            if k == STEPS:
                assert root == preset.factor * START
                assert (
                    tuple(
                        round((x - y) / math.tau)
                        for x, y in zip(prev.phases, first.phases, strict=True)
                    )
                    == preset.turns
                )
                summary[name] = {
                    "windings": preset.turns,
                    "position": str(position(root)),
                    "min_contrast": gap,
                }
    assert checks == 61440
    return {
        "paths": summary,
        "intervals": len(PATHS) * STEPS,
        "corner_pairs": checks,
        "max_root_error": worst,
    }


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
