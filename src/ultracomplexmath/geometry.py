"""Finite vectors, orthonormal frames, hypercomplex angles and oriented lines."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

from ._vectors import (
    BASE as BASE,
)
from ._vectors import (
    ZERO3 as ZERO3,
)
from ._vectors import (
    Frame as Frame,
)
from ._vectors import (
    Vector as Vector,
)
from ._vectors import (
    add as add,
)
from ._vectors import (
    angle as angle,
)
from ._vectors import (
    cross as cross,
)
from ._vectors import (
    dot as dot,
)
from ._vectors import (
    isclose as isclose,
)
from ._vectors import (
    length as length,
)
from ._vectors import (
    project as project,
)
from ._vectors import (
    reject as reject,
)
from ._vectors import (
    rotate as rotate,
)
from ._vectors import (
    scale as scale,
)
from ._vectors import (
    sub as sub,
)
from ._vectors import (
    unit as unit,
)
from ._vectors import (
    vector as vector,
)
from .core import DomainError
from .numbers import Binary, Dual, Hypercomplex


def frame(normal: Sequence[float], compare: Sequence[float]) -> Frame:
    z = unit(normal)
    y = unit(cross(z, unit(compare)))
    return unit(cross(y, z)), y, z


def to_base(value: Sequence[float], basis: Sequence[Sequence[float]]) -> Vector:
    if len(value) != len(basis) or not basis:
        raise ValueError("Coordinate and basis dimensions differ")
    result = (0.0,) * len(basis[0])
    for coefficient, axis in zip(value, basis, strict=True):
        result = add(result, scale(unit(axis), coefficient))
    return result


def from_base(value: Sequence[float], basis: Sequence[Sequence[float]]) -> Vector:
    from .linalg import real_solution

    axes = [unit(axis) for axis in basis]
    result = real_solution(list(map(list, zip(*axes, strict=True))), value)
    if result.basis:
        raise DomainError("Basis is linearly dependent")
    return result.particular


def to_frame(value: Sequence[float], normal: Sequence[float], compare: Sequence[float]) -> Vector:
    return to_base(value, frame(normal, compare))


def from_frame(value: Sequence[float], normal: Sequence[float], compare: Sequence[float]) -> Vector:
    return from_base(value, frame(normal, compare))


def azimuth(
    value: Sequence[float], normal: Sequence[float] = BASE[2], compare: Sequence[float] = BASE[0]
) -> float:
    x, y, _ = from_frame(value, normal, compare)
    return math.atan2(y, x)


def vector_from_angle(value: Hypercomplex) -> Vector:
    a, b = value.real, value.imag
    if isinstance(value, Binary):
        radius, z = math.cos(b), math.sin(b)
    elif isinstance(value, Dual):
        radius, z = 1.0, b
    else:
        radius, z = math.cosh(b), math.sinh(b)
    return math.cos(a) * radius, math.sin(a) * radius, z


def angle_from_vector(
    value: Sequence[float], kind: type[Hypercomplex] = Binary
) -> tuple[Hypercomplex, float]:
    x, y, z = value
    radial = math.hypot(x, y)
    a = math.atan2(y, x)
    if issubclass(kind, Binary):
        magnitude = math.hypot(radial, z)
        if magnitude == 0:
            raise DomainError("Zero has no direction")
        return kind(a, math.atan2(z, radial)), magnitude
    if issubclass(kind, Dual):
        if radial == 0:
            raise DomainError("Dual angles require a nonzero xy projection")
        return kind(a, z / radial), radial
    if radial <= abs(z):
        raise DomainError("Complex angles require x²+y² > z²")
    ratio = abs(z) / radial
    magnitude = radial * math.sqrt(1 - ratio) * math.sqrt(1 + ratio)
    return kind(a, math.asinh(z / magnitude)), magnitude


@dataclass(frozen=True)
class Line:
    point: Vector
    direction: Vector

    def __post_init__(self) -> None:
        if len(self.point) != 3 or len(self.direction) != 3:
            raise ValueError("Lines require three dimensions")
        object.__setattr__(self, "point", vector(self.point))
        object.__setattr__(self, "direction", unit(vector(self.direction)))

    def at(self, parameter: float) -> Vector:
        return add(self.point, scale(self.direction, parameter))

    def closest_points(
        self, other: Line, *, angular_tolerance: float = 1e-12
    ) -> tuple[Vector, Vector]:
        """Closest pair. Parallelism uses the sine of the angle between unit axes."""
        if not math.isfinite(angular_tolerance) or not 0 <= angular_tolerance < 1:
            raise ValueError("Angular tolerance must belong to [0, 1)")
        v, w = self.direction, other.direction
        offset = sub(other.point, self.point)
        normal = cross(v, w)
        sine = length(normal)
        if sine <= angular_tolerance:
            return self.point, other.at(-dot(w, offset))
        axis = unit(normal)
        t = dot(cross(offset, w), axis) / sine
        u = dot(cross(offset, v), axis) / sine
        return self.at(t), other.at(u)

    def connecting_normal(self, other: Line) -> Vector:
        first, second = self.closest_points(other)
        return sub(second, first)

    def intersection(
        self, other: Line, *, tolerance: float = 1e-10, angular_tolerance: float = 1e-12
    ) -> Vector:
        """Unique intersection with separate distance and parallelism tolerances."""
        if tolerance < 0 or not math.isfinite(tolerance):
            raise ValueError("Distance tolerance must be nonnegative and finite")
        first, second = self.closest_points(other, angular_tolerance=angular_tolerance)
        if length(sub(first, second)) > tolerance:
            raise DomainError("Lines do not intersect")
        if length(cross(self.direction, other.direction)) <= angular_tolerance:
            raise DomainError("Coincident lines have no unique intersection")
        return scale(add(first, second), 0.5)

    def normalized_pair(self, other: Line) -> tuple[Line, Line]:
        first, second = self.closest_points(other)
        return Line(first, self.direction), Line(second, other.direction)

    def dual_angle(self, other: Line) -> Dual:
        radians = angle(self.direction, other.direction)
        orientation = dot(cross(self.direction, other.direction), sub(other.point, self.point))
        return Dual(-radians if orientation < 0 else radians, length(self.connecting_normal(other)))

    def transcend(self, screw: Sequence[float], value: Dual) -> Line:
        return Line(
            add(self.point, scale(unit(screw), value.imag)),
            rotate(self.direction, screw, value.real),
        )
