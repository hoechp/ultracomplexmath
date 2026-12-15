"""Lossless plane-wave scattering, including a directional thickness derivative.

The transfer example exposes the geometry of [H:E]. For long stacks, keep both
directions of travel at each port and recover transmitted power from its amplitude.
Use one polarization per call so that a very dark mode survives beside a bright one.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

from examples.engineering_inputs import LAYERS, optical_media, positive
from ultracomplexmath import ONE, I, Ultra


@dataclass(frozen=True)
class Scattering:
    """Tangential electric amplitudes for incidence from the left and from the right."""

    reflection: Ultra
    transmission: Ultra
    reverse_reflection: Ultra
    reverse_transmission: Ultra

    def then(self, right: Scattering) -> Scattering:
        """Eliminate the internal waves at a shared port with the same admittance."""
        back = self.reverse_reflection * right.reflection
        denominator = ONE - back
        return Scattering(
            self.reflection
            + self.reverse_transmission * right.reflection * self.transmission / denominator,
            right.transmission * self.transmission / denominator,
            right.reverse_reflection
            + right.transmission
            * self.reverse_reflection
            * right.reverse_transmission
            / denominator,
            self.reverse_transmission * right.reverse_transmission / denominator,
        )


@dataclass(frozen=True)
class Coating:
    amplitudes: Scattering
    entrance: float
    exit: float

    def _powers(self) -> tuple[Ultra, Ultra]:
        # In this lossless model the darker port controls both changes.
        # Near a perfect reflector, differentiating |r|² can cancel two
        # large terms and destroy dR even when dT is well resolved.
        reflected = self.amplitudes.reflection.abs2()
        transmitted = (self.exit / self.entrance) * self.amplitudes.transmission.abs2()
        if transmitted.real < reflected.real:
            return ONE - transmitted, transmitted
        return reflected, ONE - reflected

    @property
    def reflectance(self) -> Ultra:
        return self._powers()[0]

    @property
    def transmittance(self) -> Ultra:
        return self._powers()[1]


def _interface(left: float, right: float, phase: Ultra = ONE) -> Scattering:
    """Fresnel interface followed by an optional single pass in the medium on the right."""
    total = left + right
    r = Ultra((left - right) / total)
    return Scattering(r, (2 * left / total) * phase, -r * phase**2, (2 * right / total) * phase)


def coating_scattering(
    wavelength_nm: float,
    angle_deg: float = 0.0,
    *,
    polarization: str = "s",
    layers: Sequence[tuple[float, float]] = LAYERS,
    substrate_index: float = 1.52,
    scales: Sequence[float] | None = None,
    direction: Sequence[float] | None = None,
) -> Coating:
    """Return two-sided scattering for a propagating, lossless stack.

    Air incidence, tangential fields, exp(+i omega t). Each thickness is
    d[k] * (scales[k] + epsilon * direction[k]) with d in nm. Default scales
    are one and the default derivative varies the first layer alone.
    """
    if polarization not in ("s", "p"):
        raise ValueError("Choose s or p polarization")
    indices, cosines = optical_media(wavelength_nm, angle_deg, layers, substrate_index, 1)
    q = [n * c if polarization == "s" else n / c for n, c in zip(indices, cosines, strict=True)]
    n = len(layers)
    factors = tuple(scales) if scales is not None else (1.0,) * n
    seeds = tuple(direction) if direction is not None else tuple(float(k == 0) for k in range(n))
    if len(factors) != n or len(seeds) != n:
        raise ValueError("Each layer needs one scale and one direction component")
    tail = _interface(q[-2], q[-1])
    for k in reversed(range(n)):
        positive(scale=factors[k])
        if not math.isfinite(seeds[k]):
            raise ValueError("Expected finite direction components")
        index, thickness = layers[k]
        phase = math.tau * index * cosines[k + 1] * thickness / wavelength_nm
        delay = (-I * phase * Ultra(factors[k], eps=seeds[k])).exp()
        tail = _interface(q[k], q[k + 1], delay).then(tail)
    return Coating(tail, q[0], q[-1])
