"""Two-mode matrix exponentials without packing unequal output channels."""

import math

from .core import ONE, ZERO, Ultra

type Matrix = tuple[tuple[Ultra, Ultra], tuple[Ultra, Ultra]]


def _square(matrix: Matrix) -> Matrix:
    (a, b), (c, d) = matrix
    trace = a + d
    pair = b * c
    return ((a * a + pair, trace * b), (trace * c, d * d + pair))


def _rotation(offset: Ultra, b: Ultra, time: float) -> tuple[Ultra, Ultra] | None:
    """cos(wt), sin(wt)/w for a skew-Hermitian traceless part."""
    x, y, z = offset.i, b.real, b.i
    w = math.hypot(x, y, z)
    if not w or w * abs(time) < 0.25:
        return None
    dw = math.fsum((x / w * offset.eps_i, y / w * b.eps, z / w * b.eps_i))
    frequency = Ultra.dual(w, dw)
    phase = frequency * time
    return phase.cos(), phase.sin() / frequency


def exponential(matrix: Matrix, time: float) -> Matrix:
    """Evaluate in four separate complex-dual entries, including at a double root."""
    (a, b), (c, d) = matrix
    if not time:
        return ((ONE, ZERO), (ZERO, ONE))
    if not b and not c:
        return (((a * time).exp(), ZERO), (ZERO, (d * time).exp()))
    if a.real == d.real and a.eps == d.eps and c == -b.conjugate():
        mu = a * 0.5 + d * 0.5
        offset = a * 0.5 - d * 0.5
        rotation = _rotation(offset, b, time)
        if rotation:
            even, odd = rotation
            factor = (mu * time).exp()
            return (
                ((even + offset * odd) * factor, b * odd * factor),
                (c * odd * factor, (even - offset * odd) * factor),
            )
    # General case. Scale the body before squaring it. No singular
    # eigenvector matrix or reciprocal of the eigenvalue gap is needed.
    size = max(abs(x) for v in (a, b, c, d) for x in (v.real, v.i))
    n = max(0, math.frexp(size)[1] + math.frexp(abs(time))[1] + 2) if size else 0
    if n <= 10:
        # A repeated eigenvalue has an exactly terminating centered series.
        # Avoid creating a spurious residual by squaring such a solution.
        body = ((a.primal - d.primal) * (time / 2)) ** 2 + (b.primal * time) * (c.primal * time)
        if abs(body) <= 1:
            n = 0
    step = math.ldexp(time, -n)
    a, b, c, d = (v * step for v in (a, b, c, d))
    mu, offset = (a + d) * 0.5, (a - d) * 0.5
    delta = offset * offset + b * c
    # cosh(sqrt(delta)) and sinh(sqrt(delta))/sqrt(delta). With |delta| <= 1
    # the first dropped body term is at most 1/34! before squaring.
    even = odd = ONE
    for k in range(16, 0, -1):
        even = 1 + delta * (even / ((2 * k) * (2 * k - 1)))
        odd = 1 + delta * (odd / ((2 * k) * (2 * k + 1)))
    factor = mu.exp()
    result = (
        ((even + offset * odd) * factor, b * odd * factor),
        (c * odd * factor, (even - offset * odd) * factor),
    )
    for _ in range(n):
        result = _square(result)
    return result
