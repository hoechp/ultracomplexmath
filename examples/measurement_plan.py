"""Choose an optical reading *before* testing it on synthetic measurements.

Two readings estimate thickness a and a common additive offset b under c=1.
Rank the unused settings by sensitivity to second-layer drift c after refitting.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from itertools import product
from typing import NamedTuple

from examples.engineering_inputs import LAYERS, positive
from examples.scattering import coating_scattering


class Setting(NamedTuple):
    wavelength: int
    angle: int
    polarization: str


@dataclass(frozen=True)
class Check:
    setting: Setting
    weight: float
    residual_slope: float
    predicted_sd: float

    @property
    def score(self) -> float:
        """Local effect of 1% second-layer drift in residual standard deviations."""
        return 0.01 * abs(self.residual_slope) / self.predicted_sd


@dataclass(frozen=True)
class Plan:
    fit: tuple[Setting, Setting]
    checks: tuple[Check, ...]
    thickness_sd: float
    sigma: float


def response(setting: Setting, first=1.0, second=1.0, *, direction=(1.0, 0.0)):
    """Two-sided model evaluated with one chosen first variation."""
    return coating_scattering(
        setting.wavelength,
        setting.angle,
        polarization=setting.polarization,
        scales=(first, second),
        direction=direction,
    ).reflectance


def design(sigma: float = 0.0002) -> Plan:
    """Independent, equal readout noise in absolute reflectance units."""
    positive(sigma=sigma)
    slopes = {}
    for w, angle, pol in product(range(400, 701, 25), range(0, 61, 15), "sp"):
        setting = Setting(w, angle, pol)
        slopes[setting] = (
            response(setting).eps,
            response(setting, direction=(0.0, 1.0)).eps,
        )
    high = max(slopes, key=lambda x: slopes[x][0])
    low = min(slopes, key=lambda x: slopes[x][0])
    a1, c1 = slopes[high]
    a2, c2 = slopes[low]
    checks = []
    for setting, (a, c) in slopes.items():
        if setting in (high, low):
            continue
        t = (a - a2) / (a1 - a2)
        h = c - t * c1 - (1 - t) * c2
        sd = sigma * math.sqrt(1 + t * t + (1 - t) ** 2)
        checks.append(Check(setting, t, h, sd))
    checks.sort(key=lambda x: x.score, reverse=True)
    return Plan((high, low), tuple(checks), sigma * math.sqrt(2) / (a1 - a2), sigma)


def transfer(setting: Setting, first, *, trig=math):
    """Two direct characteristic matrices with c=1. Accept a scalar or a NumPy batch."""
    wavelength, angle, polarization = setting
    transverse = math.sin(math.radians(angle))
    n1, n2 = (n for n, _ in LAYERS)
    ns = 1.0, n1, n2, 1.52
    normal = [math.sqrt(n * n - transverse**2) for n in ns]
    q0, q1, q2, qs = (
        normal if polarization == "s" else [n * n / k for n, k in zip(ns, normal, strict=True)]
    )
    phase2 = math.tau * LAYERS[1][1] * normal[2] / wavelength
    c2, u2 = math.cos(phase2), 1j * math.sin(phase2)
    h2, e2 = c2 * qs + q2 * u2, c2 + u2 * qs / q2
    phase1 = math.tau * LAYERS[0][1] * normal[1] * first / wavelength
    c1, u1 = trig.cos(phase1), 1j * trig.sin(phase1)
    h, e = c1 * h2 + q1 * u1 * e2, c1 * e2 + u1 * h2 / q1
    return abs((q0 * e - h) / (q0 * e + h)) ** 2


def fit_offset(plan: Plan, y1, y2, *, bracket=(0.9, 1.1)):
    """Invert the contrast on a specified branch. Reject data outside the bracket.

    Use the nominal manufacturing band unless explicitly exploring another root.
    A sign change alone does not establish uniqueness on an arbitrary interval.
    """
    import numpy as np

    if (
        len(bracket) != 2
        or not all(math.isfinite(x) and x > 0 for x in bracket)
        or bracket[0] >= bracket[1]
    ):
        raise ValueError("Invalid thickness bracket")
    x, y = plan.fit

    def contrast(a):
        return transfer(x, a, trig=np) - transfer(y, a, trig=np)

    target = np.asarray(y1, dtype=float) - np.asarray(y2, dtype=float)
    lo, hi = bracket
    first, last = contrast(lo), contrast(hi)
    lower, upper = sorted((first, last))
    if lower == upper or not np.all(np.isfinite(target) & (lower <= target) & (target <= upper)):
        raise ValueError("Reading contrast outside this bracket")
    increasing = first < last
    for _ in range(50):
        mid = (lo + hi) / 2
        left = (contrast(mid) < target) == increasing
        lo, hi = np.where(left, mid, lo), np.where(left, hi, mid)
    a = (lo + hi) / 2
    b = ((y1 - transfer(x, a, trig=np)) + (y2 - transfer(y, a, trig=np))) / 2
    return a, b


def main():
    plan = design()
    print("Fit the first scale and a shared offset at", *plan.fit)
    print("Local thickness SD", f"{plan.thickness_sd:.6g}")
    for check in plan.checks[:3]:
        print(check.setting, f"score {check.score:.4f}, residual SD {check.predicted_sd:.6g}")


if __name__ == "__main__":
    main()
