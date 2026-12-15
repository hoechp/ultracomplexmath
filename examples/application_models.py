"""Forward models and inverse problems for waves and an articulated arm."""

from __future__ import annotations

import math

from examples._channels import MINUS as P_MINUS, PLUS as P_PLUS
from ultracomplexmath import EPS, I, J

LENGTHS = (1.2, 1.0)
PACKET_WIDTH = 0.85
PACKET_K = 5.5
PACKET_OFFSET = 3.0
WAVELENGTH = 0.7


def wave_state(x, t, speed=1.0):
    """Two characteristic waves and their speed derivative in one Ultra value."""
    q = float(x) - J * ((float(speed) + EPS) * float(t) - PACKET_OFFSET)
    return (-(q * q) / PACKET_WIDTH**2 + I * PACKET_K * q).exp()


def wave_samples(xs, times):
    import numpy as np

    return np.array([[wave_state(x, t).coefficients for x in xs] for t in times])


def arm_state(theta):
    """Differentiate theta1 in the + channel, theta2 in the - channel."""
    a = float(theta[0]) + EPS * P_PLUS
    b = float(theta[1]) + EPS * P_MINUS
    return LENGTHS[0] * (I * a).exp() + LENGTHS[1] * (I * (a + b)).exp()


def arm_position_jacobian(theta):
    import numpy as np

    plus, minus = arm_state(theta).channels()
    position = np.array([plus[0].real, plus[0].imag])
    jacobian = np.array([[plus[1].real, minus[1].real], [plus[1].imag, minus[1].imag]])
    return position, jacobian


def solve_arm(target, initial, tolerance=1e-10, max_iterations=60):
    """Damped least-squares IK using the two AD Jacobian columns."""
    import numpy as np

    theta = np.array(initial, dtype=float)
    for iteration in range(max_iterations):
        point, jacobian = arm_position_jacobian(theta)
        error = np.asarray(target) - point
        if np.linalg.norm(error) < tolerance:
            return theta, iteration
        step = np.linalg.solve(jacobian.T @ jacobian + 1e-8 * np.eye(2), jacobian.T @ error)
        step *= min(1.0, 0.3 / max(float(np.linalg.norm(step)), 1e-15))
        theta += step
    raise RuntimeError("Planar arm target did not converge")


def arm_path(count=361):
    import numpy as np

    t = np.linspace(0, math.tau, count)
    radius = 0.40 + 0.115 * np.cos(5 * t)
    targets = np.column_stack((1.13 + radius * np.cos(t), 0.28 + radius * np.sin(t)))
    angles, errors, iterations = [], [], []
    guess = [-0.65, 1.45]
    for target in targets:
        guess, count = solve_arm(target, guess)
        actual, _ = arm_position_jacobian(guess)
        angles.append(guess.copy())
        errors.append(float(np.linalg.norm(actual - target)))
        iterations.append(count)
    return targets, np.array(angles), np.array(errors), iterations


def arm_joints(theta):
    # Link endpoints are also evaluated through the ultracomplex exponential.
    import numpy as np

    elbow = LENGTHS[0] * (I * float(theta[0])).exp()
    tip, _ = arm_position_jacobian(theta)
    return np.array([[0, 0], [elbow.real, elbow.i], tip])


def interference_field(x, z, separation):
    """Two coherent scalar 3D point sources, sampled in the x-z plane (z>0)."""
    if z <= 0 or separation <= 0:
        raise ValueError("Positive detector distance and source separation required")
    offset = float(x) - J * (float(separation) + EPS) / 2
    radius = (offset * offset + float(z) ** 2).sqrt()
    return (I * (math.tau / WAVELENGTH) * radius).exp() / radius


def interference_intensity(x, z, separation):
    value = interference_field(x, z, separation)
    amplitude = 2 * complex(value.real, value.i)
    derivative = 2 * complex(value.eps, value.eps_i)
    # Fixed distance compensation makes screen intensities approximately order one.
    return abs(amplitude) ** 2 * z * z / 4, 2 * (
        amplitude.conjugate() * derivative
    ).real * z * z / 4


def fit_separation(xs, observed, distance, initial=2.0):
    import numpy as np

    separation = float(initial)
    history = []
    for _ in range(20):
        values = np.array([interference_intensity(x, distance, separation) for x in xs])
        residual, gradient = values[:, 0] - observed, values[:, 1]
        cost = float(np.dot(residual, residual))
        history.append((separation, cost))
        step = -float(np.dot(gradient, residual) / np.dot(gradient, gradient))
        if abs(step) < 1e-11:
            break
        for scale in (1, 0.5, 0.25, 0.125, 0.0625, 0.03125):
            candidate = separation + scale * step
            if not 0.2 < candidate < 5.0:
                continue
            changed = np.array([interference_intensity(x, distance, candidate)[0] for x in xs])
            if np.dot(changed - observed, changed - observed) < cost:
                separation = candidate
                break
        else:
            break
    return separation, np.array(history)
