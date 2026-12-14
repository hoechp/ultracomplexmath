"""Shared Euclidean operations on real coordinates."""

from __future__ import annotations

import math
from collections.abc import Sequence

from .core import DomainError

type Vector = tuple[float, ...]
type Frame = tuple[Vector, Vector, Vector]
BASE: Frame = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
ZERO3: Vector = (0.0, 0.0, 0.0)


def vector(values: Sequence[float]) -> Vector:
    result = tuple(map(float, values))
    if not result or not all(map(math.isfinite, result)):
        raise ValueError("A vector must have finite coordinates and positive dimension")
    return result


def add(a: Sequence[float], b: Sequence[float]) -> Vector:
    return tuple(x + y for x, y in zip(a, b, strict=True))


def sub(a: Sequence[float], b: Sequence[float]) -> Vector:
    return tuple(x - y for x, y in zip(a, b, strict=True))


def scale(a: Sequence[float], factor: float) -> Vector:
    return tuple(x * factor for x in a)


def dot(a: Sequence[float], b: Sequence[float] | None = None) -> float:
    return math.fsum(x * y for x, y in zip(a, a if b is None else b, strict=True))


def length(a: Sequence[float]) -> float:
    return math.hypot(*a)


def unit(a: Sequence[float]) -> Vector:
    values = vector(a)
    magnitude = max(map(abs, values))
    if magnitude == 0:
        raise DomainError("A zero vector has no direction")
    scaled = tuple(x / magnitude for x in values)
    norm = math.hypot(*scaled)
    return tuple(x / norm for x in scaled)


def cross(a: Sequence[float], b: Sequence[float]) -> Vector:
    x, y, z = a
    u, v, w = b
    return y * w - z * v, z * u - x * w, x * v - y * u


def isclose(a: Sequence[float], b: Sequence[float], *, tolerance: float = 1e-10) -> bool:
    return len(a) == len(b) and all(abs(x - y) <= tolerance for x, y in zip(a, b, strict=True))


def project(a: Sequence[float], direction: Sequence[float]) -> Vector:
    axis = unit(direction)
    return scale(axis, dot(a, axis))


def reject(a: Sequence[float], direction: Sequence[float]) -> Vector:
    return sub(a, project(a, direction))


def angle(a: Sequence[float], b: Sequence[float]) -> float:
    u, v = unit(a), unit(b)
    # The half-angle formula retains small angles and is stable near pi.
    return 2 * math.atan2(length(sub(u, v)), length(add(u, v)))


def rotate(value: Sequence[float], axis: Sequence[float], radians: float) -> Vector:
    n = unit(axis)
    c, s = math.cos(radians), math.sin(radians)
    return add(add(scale(value, c), scale(cross(n, value), s)), scale(n, dot(n, value) * (1 - c)))
