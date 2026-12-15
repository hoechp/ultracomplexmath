"""Trace selected exact and field workloads. Use --large to include 128,000 samples."""

import argparse
import gc
import platform
import time
import tracemalloc

import ultracomplexmath as u


def measure(label, operation):
    gc.collect()
    tracemalloc.start()
    try:
        start = time.perf_counter()
        value = operation()
        elapsed = time.perf_counter() - start
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    print(f"{label} {elapsed:.6f} s, {peak} Python bytes")
    return value


def exact(n):
    nodes = list(range(n))
    p = (u.QONE + u.QJ) / 2
    a = u.ExactMatrix(
        [
            [
                ((n + 1 if i == j else 1) + p * int(i == j)) * u.QONE + u.QEPS * (i - j)
                for j in nodes
            ]
            for i in nodes
        ]
    )
    values = [u.ExactUltra(i, 1, 2, -i, 3, 4, 5, 6) for i in nodes]
    measure(f"product n={n}", lambda: a @ a)
    inv = measure(f"inverse n={n}", a.inverse)
    assert a @ inv == inv @ a == u.ExactMatrix.identity(n)
    poly = measure(f"Hermite n={n}", lambda: u.ExactPolynomial.hermite(nodes, values, values))
    derivative = poly.derivative()
    assert all(poly(x) == target == derivative(x) for x, target in zip(nodes, values, strict=True))


def plane(shape):
    square = u.ParametricSurface(
        lambda p: (p[0], p[1], 0), lambda p: ((1, 0), (0, 1), (0, 0)), ((0, 1), (0, 1))
    )
    seed = u.ONE + u.EPS * u.I * 1e-120
    field = u.UltraField.constant(seed, square.space)
    result = measure(f"surface {shape}", lambda: square.integrate(field, shape=shape))
    assert result == seed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--large", action="store_true")
    args = parser.parse_args()
    print(platform.python_version(), platform.system(), u.__version__)
    for n in (2, 4, 8):
        exact(n)
    plane((40, 50))
    if args.large:
        plane((160, 200))
        plane((320, 400))
