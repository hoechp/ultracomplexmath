"""Source-free vacuum electrodynamics in normalized units c = ε₀ = μ₀ = 1.

A physical vector has three entries F = E + ij B. Fourier amplitudes and
epsilon variations use the whole scalar algebra. Time is measured as ct.
"""

from __future__ import annotations

import cmath
import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from typing import Literal

from ._lorentz import rapid_boost, rest_boost
from .core import ZERO, I, J, Scalar, Ultra
from .fields import UltraField, _real

type Vector = tuple[Ultra, Ultra, Ultra]
type Direction = tuple[float, float, float]
IJ = I * J


def _vector(values: Sequence[Scalar]) -> Vector:
    x, y, z = values
    return Ultra.coerce(x), Ultra.coerce(y), Ultra.coerce(z)


def _direction(values: Sequence[float]) -> Direction:
    x, y, z = values
    return _real(x, "x"), _real(y, "y"), _real(z, "z")


def _cross(a: Sequence[Ultra | float], b: Sequence[Ultra]) -> Vector:
    x, y, z = a
    u, v, w = b
    return y * w - z * v, z * u - x * w, x * v - y * u


def _dot(a: Sequence[Ultra | float], b: Vector) -> Ultra:
    return sum((x * y for x, y in zip(a, b, strict=True)), ZERO)


def _pack(electric: Sequence[Scalar], magnetic: Sequence[Scalar]) -> Vector:
    e, b = _vector(electric), _vector(magnetic)
    if any(v != v.conjugate("j") for v in (*e, *b)):
        raise ValueError("E and B components must be complex-dual amplitudes without j")
    return _vector([x + IJ * y for x, y in zip(e, b, strict=True)])


def _physical(v: Ultra) -> Ultra:
    # Half the sum with the physical reality involution conj_i(conj_j(v)).
    return Ultra(real=v.real, ij=v.ij, eps=v.eps, eps_ij=v.eps_ij)


@dataclass(frozen=True, slots=True)
class MaxwellState:
    """Real electromagnetic field at one event, with an optional first variation."""

    components: Vector

    def __post_init__(self) -> None:
        v = _vector(self.components)
        if any(x != _physical(x) for x in v):
            raise ValueError("A physical field needs E and B real in both epsilon layers")
        object.__setattr__(self, "components", v)

    @classmethod
    def from_fields(cls, electric: Sequence[Scalar], magnetic: Sequence[Scalar]) -> MaxwellState:
        return cls(_pack(electric, magnetic))

    @property
    def electric(self) -> Vector:
        return _vector([Ultra.dual(x.real, x.eps) for x in self.components])

    @property
    def magnetic(self) -> Vector:
        return _vector([Ultra.dual(x.ij, x.eps_ij) for x in self.components])

    @property
    def invariant(self) -> Ultra:
        """F·F = E² − B² + 2ij E·B, including its variation."""
        return _dot(self.components, self.components)

    @property
    def energy(self) -> Ultra:
        e, b = self.electric, self.magnetic
        return (_dot(e, e) + _dot(b, b)) * 0.5

    @property
    def poynting(self) -> Vector:
        return _cross(self.electric, self.magnetic)

    def boosted(self, direction: Sequence[float], rapidity: float) -> MaxwellState:
        """Fields measured at this same event by an observer moving along direction."""
        n = _direction(direction)
        r = _real(rapidity, "Rapidity")
        scale = max(map(abs, n))
        if not scale:
            raise ValueError("A boost needs a nonzero direction")
        if not r:
            return self
        if abs(r) >= 1:
            # Transform both layers independently. A variation of a null
            # wave does not have to be a null wave in the same direction.
            a, b, c = self.components
            e, h = rapid_boost(n, r, (a.real, b.real, c.real), (a.ij, b.ij, c.ij))
            de, dh = rapid_boost(n, r, (a.eps, b.eps, c.eps), (a.eps_ij, b.eps_ij, c.eps_ij))
            return MaxwellState(
                _vector([Ultra(real=e[i], ij=h[i], eps=de[i], eps_ij=dh[i]) for i in range(3)])
            )

        # exp(r) is well conditioned here. Retain the tiny O(r) and O(r²)
        # terms explicitly instead of subtracting almost equal exponentials.
        x, y, z = (v / scale for v in n)
        length = math.hypot(x, y, z)
        n = (x / length, y / length, z / length)
        parallel = _dot(n, self.components)
        cross = _cross(n, self.components)

        def transform(axis: float, v: Ultra, w: Ultra) -> Ultra:
            transverse = v - axis * parallel
            return v + (2 * math.sinh(r / 2) ** 2) * transverse - math.sinh(r) * IJ * w

        return MaxwellState(
            _vector(
                [
                    transform(axis, v, w)
                    for axis, v, w in zip(n, self.components, cross, strict=True)
                ]
            )
        )

    def energy_rest_boost(self) -> tuple[Direction, float]:
        """Minimum-speed boost canceling the energy flux of the real body.

        A zero flux needs no boost. A nonzero exactly null field admits
        none. Classification uses the represented inputs without a noise
        tolerance and excludes the epsilon variation.
        """
        a, b, c = self.components
        return rest_boost((a.real, b.real, c.real), (a.ij, b.ij, c.ij))


@dataclass(frozen=True, slots=True, init=False)
class MaxwellMode:
    """One real Fourier harmonic Re((E_k,B_k) exp(i k·x)) at t=0."""

    wavevector: Direction
    amplitude: Vector
    _quadrature: Vector = field(repr=False)
    _frequency: float = field(repr=False)

    def __init__(
        self, wavevector: Sequence[float], electric: Sequence[Scalar], magnetic: Sequence[Scalar]
    ) -> None:
        k = _direction(wavevector)
        magnitude = math.hypot(*k)
        if not math.isfinite(magnitude):
            raise ValueError("Unrepresentable wave number")
        a = _pack(electric, magnetic)
        n = (k[0] / magnitude, k[1] / magnitude, k[2] / magnitude) if magnitude else (0.0, 0.0, 0.0)
        # Check real, imaginary and both tangent parts separately for both fields.
        for column in zip(*(v.coefficients for v in a), strict=True):
            scale = max(map(abs, column))
            if (
                scale
                and abs(math.fsum(axis * (v / scale) for axis, v in zip(n, column, strict=True)))
                > 1e-12
            ):
                raise ValueError("Vacuum modes need transverse electric and magnetic amplitudes")
        if not magnitude and any(v != _physical(v) for v in a):
            raise ValueError("A uniform mode must have real electric and magnetic fields")
        object.__setattr__(self, "wavevector", k)
        object.__setattr__(self, "amplitude", a)
        object.__setattr__(self, "_frequency", magnitude)
        object.__setattr__(self, "_quadrature", _vector([J * v for v in _cross(n, a)]))

    @classmethod
    def traveling(cls, wavevector: Sequence[float], electric: Sequence[Scalar]) -> MaxwellMode:
        """Forward wave with B = k̂ × E; complex polarization is allowed."""
        k = _direction(wavevector)
        length = math.hypot(*k)
        if not length or not math.isfinite(length):
            raise ValueError("A traveling wave needs a nonzero finite wave number")
        e = _vector(electric)
        return cls(k, e, _cross([v / length for v in k], e))

    def spectrum(self, time: float) -> Vector:
        """Packed Fourier coefficient after exact-in-time modal evolution (binary64)."""
        phase = self._frequency * _real(time, "Time")
        c, s = math.cos(phase), math.sin(phase)
        return _vector(
            [c * a + s * b for a, b in zip(self.amplitude, self._quadrature, strict=True)]
        )

    def at(self, position: Sequence[float], time: float = 0) -> MaxwellState:
        x = _direction(position)
        phase = cmath.rect(1.0, math.fsum(k * u for k, u in zip(self.wavevector, x, strict=True)))
        return MaxwellState(_vector([_physical(v * phase) for v in self.spectrum(time)]))


@dataclass(frozen=True, slots=True, init=False)
class MaxwellField:
    """A superposition of arbitrary transverse harmonics and uniform backgrounds."""

    modes: tuple[MaxwellMode, ...]

    def __init__(self, modes: Iterable[MaxwellMode]) -> None:
        values = tuple(modes)
        if any(not isinstance(m, MaxwellMode) for m in values):
            raise TypeError("A Maxwell field requires MaxwellMode instances")
        object.__setattr__(self, "modes", values)

    def at(self, x: float, y: float, z: float, *, time: float = 0) -> MaxwellState:
        position, t = _direction((x, y, z)), _real(time, "Time")
        values = [mode.at(position, t).components for mode in self.modes]
        return MaxwellState(
            _vector(
                [
                    Ultra.from_coefficients(
                        math.fsum(v[axis].coefficients[k] for v in values) for k in range(8)
                    )
                    for axis in range(3)
                ]
            )
        )

    def component(self, axis: Literal["x", "y", "z"]) -> UltraField:
        """Expose one packed coordinate as a normal 3+1 UltraField for slices and grids."""
        index = ("x", "y", "z").index(axis)
        return UltraField(
            lambda p: self.at(*p.position, time=p["t"]).components[index], name=f"F_{axis}"
        )
