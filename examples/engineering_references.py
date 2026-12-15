"""Independent scalar references for the three engineering models."""

from __future__ import annotations

import cmath
import math

from examples.engineering_inputs import (
    DEFAULT_CIRCUIT,
    LAYERS,
    optical_media,
    positive,
)


def coating_reference(wavelength_nm, angle_deg=0.0, scale=1.0, layers=LAYERS, substrate_index=1.52):
    """Independent ordinary-complex Fresnel reflection recursion, no matrices."""
    ns, cs = optical_media(wavelength_nm, angle_deg, layers, substrate_index, scale)
    result = []
    for polarization in ("s", "p"):
        qs = [n * c if polarization == "s" else n / c for n, c in zip(ns, cs, strict=True)]
        r = (qs[-2] - qs[-1]) / (qs[-2] + qs[-1])
        for k in reversed(range(len(layers))):
            n, d = layers[k]
            delta = 2 * math.pi * n * cs[k + 1] * d * (scale if k == 0 else 1) / wavelength_nm
            interface = (qs[k] - qs[k + 1]) / (qs[k] + qs[k + 1])
            propagation = cmath.exp(-2j * delta)
            r = (interface + r * propagation) / (1 + interface * r * propagation)
        result.append(r)
    return tuple(result)


def impedance_reference(frequency_hz, circuit=DEFAULT_CIRCUIT):
    """Independent series/parallel reduction and its explicit derivatives."""
    positive(frequency_hz=frequency_hz)
    omega = 2 * math.pi * frequency_hz
    d = 1 + 1j * omega * circuit.rct * circuit.cdl
    branch = circuit.rp + circuit.rct / d
    y = 1j * omega * circuit.cf + 1 / branch
    z = circuit.rs + 1 / y
    return z, circuit.rp / (y * branch) ** 2, circuit.rct / (y * branch * d) ** 2


def oscillator_reference(tau, damping):
    """Independent continuous solution for q(0)=1, v(0)=0, v=dq/dtau."""
    if not math.isfinite(damping) or damping < 0 or not math.isfinite(tau) or tau < 0:
        raise ValueError("tau and damping must be finite and nonnegative")
    delta = damping * damping - 1
    decay = math.exp(-damping * tau)
    if delta == 0:
        return decay * (1 + tau), -decay * tau
    if abs(delta) * tau * tau < 1e-6:
        # Entire C_delta/S_delta series removes cancellation close to criticality.
        x = delta * tau * tau
        c = 1 + x / 2 + x * x / 24 + x**3 / 720
        s = tau * (1 + x / 6 + x * x / 120 + x**3 / 5040)
        return decay * (c + damping * s), -decay * s
    if delta < 0:
        w = math.sqrt(-delta)
        c, s = math.cos(w * tau), math.sin(w * tau) / w
        return decay * (c + damping * s), -decay * s
    k = math.sqrt(delta)
    # Decaying eigenvalues avoid overflow in exp(-z*t)*cosh(k*t).
    slow, fast = -1 / (damping + k), -damping - k
    e1, e2 = math.exp(slow * tau), math.exp(fast * tau)
    return (-fast * e1 + slow * e2) / (2 * k), -(e1 - e2) / (2 * k)
