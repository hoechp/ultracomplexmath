"""Four rational continuations and a scalar wave with the same initial slice.

The path parameter s and the small real perturbation p are independent.
A spatial step changes s. The epsilon layer differentiates with respect to p.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction

from ultracomplexmath import QEPS, QI, QJ, QONE, ExactUltra, UltraField

STEPS = 240
A0 = (3 + 4 * QI) / 5
B0 = (-3 + 4 * QI) / 10
D = A0 * A0 - B0 * B0
ZETA = A0 * A0 + B0 * B0
START = A0 + QJ * B0 + QEPS * (A0 - QJ * B0) / 2


@dataclass(frozen=True)
class Path:
    title: str
    turns: tuple[int, int]
    factor: ExactUltra
    speed_bound: int


PATHS = {
    "right": Path("Right point", (1, 0), -QJ, 2),
    "left": Path("Left point", (0, -1), QJ, 2),
    "both": Path("Both points", (1, 1), -QONE, 4),
    "neither": Path("Neither point", (0, 0), QONE, 2),
}


def _arc(s: Fraction, quarters: int) -> ExactUltra:
    # Rational parametrization of a unit circle in quarter turns.
    k = int(quarters * s)
    t = quarters * s - k
    return QI**k * ((1 - t * t) + QI * (2 * t)) / (1 + t * t)


def coordinate(name: str, s: Fraction) -> ExactUltra:
    if not 0 <= s <= 1:
        raise ValueError("Path parameter must be in [0,1]")
    if name == "right":
        return A0 * (1 - s) - B0 * s
    if name == "left":
        return A0 * (1 - s) + B0 * s
    if name == "both":
        return A0 * _arc(s, 2)
    if name == "neither":
        return A0 + (_arc(s, 4) - 1) / 5
    raise ValueError(f"Unknown loop {name!r}")


def position(root: ExactUltra) -> ExactUltra:
    """Horizontal focus position from the right edge, including its variation."""
    a = ExactUltra(root.real, i=root.i, eps=root.eps, eps_i=root.eps_i)
    b = ExactUltra(root.j, i=root.ij, eps=root.eps_j, eps_i=root.eps_ij)
    return b.abs2() / (a.abs2() + b.abs2())


def exact_step(name: str, s: Fraction) -> tuple[ExactUltra, ExactUltra]:
    a = coordinate(name, s)
    b = -QONE / (2 * a)
    zeta = a * a + b * b
    z = a + QJ * b
    root = z + QEPS * D / (2 * z)
    return zeta, root


def wave(p: float = 0.0) -> UltraField:
    """Periodic scalar wave, in units where speed is one."""
    return UltraField.from_formula(
        "exp(-i*t)*(3*(sin(x)+i*sin(y))+(p+eps)*(-21/100+6*i/5)*exp(i*z)-j*exp(i*(2*j*z-t)))",
        parameters={"p": p},
        name="F",
    )


def wave_turns(z: float, t: float) -> tuple[int, int]:
    """Winding numbers on |zeta-1|=1 at fixed depth and time with p=0."""
    distances = [
        math.hypot(sign * math.cos(2 * sign * z - t) - 1, math.sin(2 * sign * z - t))
        for sign in (1, -1)
    ]
    if any(abs(d - 1) < 1e-12 for d in distances):
        raise ValueError("The fixed circle meets a moving zero")
    return int(distances[0] < 1), int(distances[1] < 1)


def experiment_data() -> dict[str, object]:
    """Only store path coordinates. The browser continues both roots itself."""
    paths = {}
    for name, preset in PATHS.items():
        vertices = []
        for k in range(STEPS + 1):
            a = coordinate(name, Fraction(k, STEPS))
            b = -QONE / (2 * a)
            z = a * a + b * b
            vertices.append([float(z.real), float(z.i)])
        paths[name] = {"title": preset.title, "vertices": vertices}
    return {"paths": paths, "steps": STEPS, "direction": [float(D.real), float(D.i)]}
