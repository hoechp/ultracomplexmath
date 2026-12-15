"""Scalar models and sample grids. Array helpers import NumPy only on demand."""

from __future__ import annotations

import cmath
import math

from ultracomplexmath import EPS, ONE, Binary, Complex, Dual, I, J, Ultra
from ultracomplexmath.geometry import vector_from_angle

ROOTS = tuple(cmath.exp(2j * math.pi * k / 3) for k in range(3))
OMEGA = 1.8
COUPLING = 0.36


def cosine_grid(kind, resolution=320, half_range=math.pi):
    """Return the two real output coefficients, using Ultra.cos at every pixel."""
    import numpy as np

    coordinates = np.linspace(-half_range, half_range, resolution)
    component = {Complex: 2, Binary: 1, Dual: 4}[kind]
    result = np.empty((resolution, resolution, 2))
    for row, y in enumerate(coordinates):
        for col, x in enumerate(coordinates):
            value = kind(float(x), float(y)).to_ultra().cos()
            result[row, col] = value.real, value.coefficients[component]
    return coordinates, result


def angle_surface(kind, a_values, b_values):
    import numpy as np

    return np.array(
        [[vector_from_angle(kind(float(a), float(b))) for a in a_values] for b in b_values]
    )


def coupled_state(t, coupling=COUPLING):
    """Z=z1+j*z2+eps*(d_k z1+j*d_k z2), Z(0)=1, with real k.

    d_t Z = i*(omega+j*k)*Z. Seeding k with k+eps differentiates the
    complete exponential exactly in the algebra (up to floating point).
    """
    generator = I * (OMEGA + J * (float(coupling) + EPS))
    return (float(t) * generator).exp()


def coupled_samples(times, coupling=COUPLING):
    import numpy as np

    return np.array([coupled_state(t, coupling).coefficients for t in times])


def unpack(samples):
    return (
        samples[:, 0] + 1j * samples[:, 2],
        samples[:, 1] + 1j * samples[:, 3],
        samples[:, 4] + 1j * samples[:, 6],
        samples[:, 5] + 1j * samples[:, 7],
    )


def newton_point(value, iterations=45, tolerance=1e-9):
    """Full Ultra Newton iteration; reject singular or unresolved points explicitly."""
    for iteration in range(iterations + 1):
        try:
            square = value * value
            residual = square * value - ONE
            if abs(residual) < tolerance:
                plus, minus = value.channels()
                a = min(range(3), key=lambda k: abs(plus[0] - ROOTS[k]))
                b = min(range(3), key=lambda k: abs(minus[0] - ROOTS[k]))
                return 3 * a + b, iteration, value
            if iteration == iterations:
                break
            value = value - residual / (3 * square)
        except (ArithmeticError, ValueError):
            break
    return -1, iterations, None


def newton_grid(resolution=320, progress=False):
    import numpy as np

    coordinates = np.linspace(-1.8, 1.8, resolution)
    labels = np.empty((resolution, resolution), dtype=int)
    steps = np.empty_like(labels)
    for row, y in enumerate(coordinates):
        for col, x in enumerate(coordinates):
            seed = Ultra(real=float(x), j=0.27, i=float(y), ij=0.20, eps=1)
            label, count, _ = newton_point(seed)
            labels[row, col], steps[row, col] = label, count
        if progress and row % 40 == 0:
            print(f"Newton basins: {row + 1}/{resolution} rows", flush=True)
    return coordinates, labels, steps


def mode_data():
    import numpy as np

    times = np.linspace(0, 18, 241)
    couplings = np.linspace(0.10, 0.90, 21)
    return {
        "times": np.round(times, 8).tolist(),
        "couplings": np.round(couplings, 8).tolist(),
        "omega": OMEGA,
        "samples": [np.round(coupled_samples(times, float(k)), 8).tolist() for k in couplings],
    }
