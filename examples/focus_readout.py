"""Independent optical readouts on the z=0 observation plane.

The laboratory frame uses a real electric vector. No square-root routine
of the algebra package is involved in extracting a marked focus.
"""

from __future__ import annotations

import cmath
import math
from dataclasses import dataclass
from itertools import product

from ultracomplexmath import EPS, MaxwellField, MaxwellMode


def light(p: float = 0.0) -> MaxwellField:
    """Seven transverse plane waves of frequency 5 with a seeded amplitude."""
    wave = MaxwellMode.traveling
    modes = [
        wave((3 * s, 0, 4 * t), (-0.75j * s, 0, 9j * t / 16)) for s, t in product((-1, 1), repeat=2)
    ]
    modes += [wave((0, 3 * s, 4), (1.5 * s, 0, 0)) for s in (-1, 1)]
    modes.append(wave((0, 0, 5), ((p + EPS) * (-0.21 + 1.2j), 1j, 0)))
    return MaxwellField(modes)


@dataclass(frozen=True)
class Ellipse:
    xx: float
    yy: float
    xy: float

    @property
    def readings(self) -> tuple[float, float, float]:
        """Cycle-averaged squared projections at 0, 90 and 45 degrees."""
        return self.xx / 2, self.yy / 2, (self.xx + self.yy + 2 * self.xy) / 4

    @property
    def major(self) -> float:
        return math.sqrt((self.xx + self.yy + math.hypot(self.xx - self.yy, 2 * self.xy)) / 2)

    def follow(self, previous: complex) -> complex:
        gap = math.hypot(self.xx - self.yy, 2 * self.xy)
        if gap <= 1e-12 * (self.xx + self.yy):
            raise ValueError("Unresolved foci")
        angle = math.atan2(2 * self.xy, self.xx - self.yy) / 2
        return _nearer(cmath.rect(math.sqrt(gap), angle), previous)


def _nearer(q: complex, previous: complex) -> complex:
    alignment = (q * previous.conjugate()).real
    if abs(alignment) <= 1e-14 * abs(q) * abs(previous):
        raise ValueError("Unresolved sign. Add an intermediate sample")
    return q if alignment > 0 else -q


def from_analyzers(readings: tuple[float, float, float], previous: complex) -> complex:
    """Oriented unit axis. A common positive gain and offset leave it invariant."""
    x, y, d = readings
    q = cmath.sqrt(complex(2 * (x - y), 4 * d - 2 * (x + y)))
    if not q:
        raise ValueError("A circular state has no distinguished axis")
    return _nearer(q / abs(q), previous)


def observe(field: MaxwellField, zeta: complex) -> Ellipse:
    """Recover the Gram matrix using two real samples a quarter period apart."""
    x, y = math.asin(zeta.real / 3) / 3, math.asin(zeta.imag / 3) / 3
    e, f = ([u.real for u in field.at(x, y, 0, time=t).electric] for t in (0, math.pi / 10))
    return Ellipse(e[0] ** 2 + f[0] ** 2, e[1] ** 2 + f[1] ** 2, e[0] * e[1] + f[0] * f[1])
