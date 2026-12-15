"""Ordinary complex references for the wave, arm and interference examples."""

from __future__ import annotations

import cmath
import math

from examples.application_models import LENGTHS, PACKET_K, PACKET_OFFSET, PACKET_WIDTH, WAVELENGTH


def wave_reference(x, t, speed=1.0):
    result = []
    for sign in (1, -1):
        q = x - sign * (speed * t - PACKET_OFFSET)
        f = cmath.exp(-((q / PACKET_WIDTH) ** 2) + 1j * PACKET_K * q)
        derivative = -sign * t * (-2 * q / PACKET_WIDTH**2 + 1j * PACKET_K) * f
        result.append((f, derivative))
    return result


def arm_reference(theta):
    import numpy as np

    a, b = theta
    elbow = LENGTHS[0] * cmath.exp(1j * a)
    distal = LENGTHS[1] * cmath.exp(1j * (a + b))
    p = elbow + distal
    da, db = 1j * p, 1j * distal
    return np.array([p.real, p.imag]), np.array([[da.real, db.real], [da.imag, db.imag]])


def interference_reference(x, z, separation):
    """Independent scalar propagators and their analytic distance derivatives."""
    field, derivative = 0j, 0j
    for sign in (1, -1):
        dx = x - sign * separation / 2
        r = math.hypot(dx, z)
        a = cmath.exp(1j * math.tau * r / WAVELENGTH) / r
        dr = -sign * dx / (2 * r)
        field += a
        derivative += a * (1j * math.tau / WAVELENGTH - 1 / r) * dr
    return abs(field) ** 2 * z * z / 4, 2 * (field.conjugate() * derivative).real * z * z / 4


def interference_observations():
    import numpy as np

    xs = np.linspace(-6, 6, 81)
    truth, distance = 2.4, 8.0
    exact = np.array([interference_reference(x, distance, truth)[0] for x in xs])
    observed = exact + np.random.default_rng(20261002).normal(0, 0.008, len(xs))
    return xs, observed, truth, distance
