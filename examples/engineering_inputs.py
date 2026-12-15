"""Input types, domains and synthetic media for the engineering examples."""

from __future__ import annotations

import math
from dataclasses import dataclass

# Illustrative nondispersive indices, no measured material data.
LAYERS = ((1.22, 550 / (4 * 1.22)), (1.38, 550 / (4 * 1.38)))


def positive(**values):
    for name, value in values.items():
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be finite and positive")


def optical_media(wavelength_nm, angle_deg, layers, substrate_index, scale):
    """Real propagating s/p admittances; air incidence, no absorption or TIR."""
    positive(wavelength_nm=wavelength_nm, substrate_index=substrate_index, scale=scale)
    if not math.isfinite(angle_deg) or not 0 <= angle_deg < 85:
        raise ValueError("angle_deg must be in [0, 85)")
    transverse = math.sin(math.radians(angle_deg))
    indices = [1.0] + [n for n, _ in layers] + [substrate_index]
    for n, d in layers:
        positive(index=n, thickness_nm=d)
    if any(n <= transverse for n in indices):
        raise ValueError("This example requires real propagating waves in every medium")
    cosines = [math.sqrt(1 - (transverse / n) ** 2) for n in indices]
    return indices, cosines


@dataclass(frozen=True)
class Circuit:
    """Rs + (Cf || (Rp + (Rct || Cdl))); ohms and farads."""

    rs: float = 20.0
    rp: float = 2400.0
    rct: float = 9000.0
    cf: float = 8e-9
    cdl: float = 4e-6

    def __post_init__(self):
        positive(rs=self.rs, rp=self.rp, rct=self.rct, cf=self.cf, cdl=self.cdl)


DEFAULT_CIRCUIT = Circuit()
INITIAL_CIRCUIT = Circuit(rp=1200, rct=5000)
