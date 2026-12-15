"""Coupled and projective geometry over the complete unified algebra.

Both ExactUltra and Ultra are supported, with no implicit domain conversion.
These are operators ON algebra values; their noncommutative composition does
not change the commutative multiplication of the scalar algebra itself.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from typing import Literal, overload

from . import _mode_flow
from ._dyadic import vanishing
from ._projective import as_exact, close_pairs, homogeneous, unit_determinant
from .core import NonFiniteError, NonInvertibleError, Ultra
from .exact import ExactChannel, ExactComplex, ExactUltra


def _same_domain(*values: Ultra | ExactUltra) -> None:
    if not values or type(values[0]) not in (Ultra, ExactUltra):
        raise TypeError("Use Ultra or ExactUltra coefficients explicitly")
    if any(type(v) is not type(values[0]) for v in values):
        raise TypeError("Transformation coefficients must share their coefficient domain")


@dataclass(frozen=True)
class ModeOperator[N: (Ultra, ExactUltra)]:
    """T(x)=alpha*x+beta*conj_j(x), closed under composition.

    This represents all 2x2 matrices over the complex-dual subalgebra. It adds
    mixing of the two split modes while retaining phase and sensitivities.
    """

    alpha: N
    beta: N

    def __post_init__(self) -> None:
        _same_domain(self.alpha, self.beta)

    def apply(self, value: N) -> N:
        _same_domain(self.alpha, value)
        return self.alpha * value + self.beta * value.conjugate("j")

    __call__ = apply

    def __matmul__(self, other: ModeOperator[N]) -> ModeOperator[N]:
        _same_domain(self.alpha, other.alpha)
        return ModeOperator(
            self.alpha * other.alpha + self.beta * other.beta.conjugate("j"),
            self.alpha * other.beta + self.beta * other.alpha.conjugate("j"),
        )

    def __add__(self, other: ModeOperator[N]) -> ModeOperator[N]:
        _same_domain(self.alpha, other.alpha)
        return ModeOperator(self.alpha + other.alpha, self.beta + other.beta)

    def __neg__(self) -> ModeOperator[N]:
        return ModeOperator(-self.alpha, -self.beta)

    def __sub__(self, other: ModeOperator[N]) -> ModeOperator[N]:
        return self + -other

    def scaled(self, scalar: N) -> ModeOperator[N]:
        """Left multiplication of the output by an algebra value."""
        _same_domain(self.alpha, scalar)
        return ModeOperator(scalar * self.alpha, scalar * self.beta)

    def cayley(self, step: N) -> ModeOperator[N]:
        """(Id + step*T) @ inverse(Id - step*T), with a central step.

        Exact inputs keep the entire rational map and its epsilon derivative
        exact. The denominator must be invertible. No square root of the
        generator's quadratic form is needed at the parabolic transition.
        """
        _same_domain(self.alpha, step)
        if step.conjugate("j") != step:
            raise ValueError("Cayley step must belong to the central complex-dual subalgebra")
        identity = ModeOperator(type(self.alpha)(1), type(self.alpha)(0))
        increment = self.scaled(step)
        return (identity + increment) @ (identity - increment).inverse()

    def _time(self: ModeOperator[Ultra], time: float) -> None:
        if type(self.alpha) is not Ultra:
            raise TypeError("Continuous flows require numerical Ultra coefficients")
        if isinstance(time, bool) or not isinstance(time, (int, float)) or not math.isfinite(time):
            raise ValueError("time must be a finite real number")

    def flow_matrix(self: ModeOperator[Ultra], time: float = 1.0) -> _mode_flow.Matrix:
        """Return exp(t A) in separate entries for a constant numerical generator.

        Time must be a finite real number. This avoids packing the result
        across modes. It cannot remove overflow or ill-conditioning of
        the matrix exponential itself.
        """
        self._time(time)
        return _mode_flow.exponential(self.matrix(), time)

    def flow(self: ModeOperator[Ultra], time: float = 1.0) -> ModeOperator[Ultra]:
        """Pack exp(t A) as a mode operator, checking component loss.

        Uncoupled modes reduce their scalar phases directly. A centered
        skew-Hermitian part has a closed trigonometric formula. Other
        generators use scaling and squaring of a centered entire series.
        A finite real time and numerical coefficients are required. A
        failed packing check raises NonFiniteError. Use flow_matrix to
        keep separate entries when modes have very different magnitudes.
        """
        self._time(time)
        if not self.beta:
            result = ModeOperator((self.alpha * time).exp(), Ultra())
            if self.alpha != self.alpha.conjugate("j"):
                result._check_matrix(self.flow_matrix(time))
            return result
        (a, b), (c, d) = self.flow_matrix(time)
        return ModeOperator.from_matrix(a, b, c, d)

    def _check_matrix(self: ModeOperator[Ultra], requested: _mode_flow.Matrix) -> None:
        for original, recovered in zip(requested, self.matrix(), strict=True):
            for before, after in zip(original, recovered, strict=True):
                if not after.isclose(before, rel_tol=1e-10, abs_tol=0.0):
                    raise NonFiniteError(
                        "Packed mode operator loses a matrix component. Keep separate entries or use flow_matrix()."
                    )

    def determinant(self) -> N:
        """The 2x2 determinant, embedded without a j component."""
        return self.alpha * self.alpha.conjugate("j") - self.beta * self.beta.conjugate("j")

    def inverse(self) -> ModeOperator[N]:
        determinant = self.determinant()
        return ModeOperator(self.alpha.conjugate("j") / determinant, -self.beta / determinant)

    def __pow__(self, exponent: int) -> ModeOperator[N]:
        if type(exponent) is not int:
            raise TypeError("Operator powers require an integer")
        factor = self if exponent >= 0 else self.inverse()
        result = ModeOperator(type(self.alpha)(1), type(self.alpha)(0))
        n = abs(exponent)
        while n:
            if n & 1:
                result = result @ factor
            n >>= 1
            if n:
                factor = factor @ factor
        return result

    @classmethod
    def from_matrix(cls, a: N, b: N, c: N, d: N) -> ModeOperator[N]:
        """Pack four row-major entries from one complex-dual subalgebra.

        Reject j components with ValueError. Numerical entries must survive
        unpacking within relative tolerance 1e-10 per real coefficient,
        with zero absolute tolerance, or NonFiniteError is raised.
        Exact inputs retain their rational coefficients.
        """
        _same_domain(a, b, c, d)
        if any(v.conjugate("j") != v for v in (a, b, c, d)):
            raise ValueError("Matrix entries must not contain j, ij, eps*j or eps*ij")
        if isinstance(a, Ultra):
            packed = ModeOperator(
                Ultra.from_channels(a.channels()[0], d.channels()[0]),
                Ultra.from_channels(b.channels()[0], c.channels()[0]),
            )
            packed._check_matrix(((a, b), (c, d)))
            return packed
        one, j = type(a)(1), type(a).unit(1)
        plus, minus = (one + j) / 2, (one - j) / 2
        return cls(a * plus + d * minus, b * plus + c * minus)

    def matrix(self) -> tuple[tuple[N, N], tuple[N, N]]:
        if isinstance(self.alpha, Ultra):

            def central(channel: tuple[complex, complex]) -> Ultra:
                z, w = channel
                return Ultra(z.real, i=z.imag, eps=w.real, eps_i=w.imag)

            a, d = map(central, self.alpha.channels())
            b, c = map(central, self.beta.channels())
            return ((a, b), (c, d))
        j = type(self.alpha).unit(1)
        a0 = (self.alpha + self.alpha.conjugate("j")) / 2
        a1 = j * (self.alpha - self.alpha.conjugate("j")) / 2
        b0 = (self.beta + self.beta.conjugate("j")) / 2
        b1 = j * (self.beta - self.beta.conjugate("j")) / 2
        return ((a0 + a1, b0 + b1), (b0 - b1, a0 - a1))


def _vanishing_bodies(value: Ultra | ExactUltra) -> tuple[bool, bool]:
    # Check each channel for an exact zero without evaluating a potentially
    # overflowing sum or involving its tangent.
    if isinstance(value, Ultra):
        return vanishing(*value.coefficients[:4])
    return (
        (value.real, value.i) == (-value.j, -value.ij),
        (value.real, value.i) == (value.j, value.ij),
    )


@dataclass(frozen=True)
class ProjectivePoint[N: (Ultra, ExactUltra)]:
    """Unimodular homogeneous pair [x:y] over the algebra.

    Each complex body channel must have at least one nonzero coordinate.
    Merely requiring (x,y) != (0,0) would admit invalid ring-projective points.
    """

    x: N
    y: N

    def __post_init__(self) -> None:
        _same_domain(self.x, self.y)
        if any(
            a and b
            for a, b in zip(_vanishing_bodies(self.x), _vanishing_bodies(self.y), strict=True)
        ):
            raise ValueError("Homogeneous coordinates must be unimodular in every body channel")

    def affine(self) -> N:
        """x/y in this affine chart; a nonunit y is a chart boundary, not NaN."""
        return self.x / self.y

    @property
    def charts(self) -> tuple[str, str]:
        """Per split mode: 'y' permits x/y, otherwise 'x' permits y/x."""
        p, m = _vanishing_bodies(self.y)
        return ("x" if p else "y", "x" if m else "y")

    def equivalent(
        self, other: ProjectivePoint[N], *, rel_tol: float = 1e-9, abs_tol: float = 1e-12
    ) -> bool:
        """Compare points including their variations in both split channels.

        Exact inputs require a zero cross product. Numerical inputs use
        chordal distance <= max(abs_tol, rel_tol) for the base point.
        For the projector tangent, rel_tol scales the larger tangent norm.
        Both distances use the Frobenius norm divided by sqrt(2). This
        symmetric tolerance test need not be transitive.
        """
        _same_domain(self.x, other.x)
        if isinstance(self.x, ExactUltra):
            return self.x * other.y == self.y * other.x
        return close_pairs(self.x, self.y, other.x, other.y, rel_tol, abs_tol)


type Chart = Literal["x", "y"]


@dataclass(frozen=True, slots=True)
class ChartCoordinate[C: (complex, ExactComplex)]:
    """A single split channel in the chart named for its denominator."""

    chart: Chart
    value: C
    tangent: C

    def approximate(self: ChartCoordinate[ExactComplex]) -> ChartCoordinate[complex]:
        try:
            return ChartCoordinate(
                self.chart,
                complex(self.value.real, self.value.imag),
                complex(self.tangent.real, self.tangent.imag),
            )
        except OverflowError as error:
            raise NonFiniteError("Projective coordinate exceeds binary64") from error


def _chart_coordinate(
    x: ExactChannel, y: ExactChannel, previous: Chart | None
) -> ChartCoordinate[ExactComplex]:
    nx, ny = x[0].determinant, y[0].determinant
    # Compare squared magnitudes. Switch at a factor of two; an initial tie prefers y.
    if previous == "x":
        use_x = 4 * nx > ny
    elif previous == "y":
        use_x = nx >= 4 * ny
    else:
        use_x = nx > ny
    chart: Chart = "x" if use_x else "y"
    (a, da), (b, db) = (y, x) if use_x else (x, y)
    value = a / b
    return ChartCoordinate(chart, value, (da - value * db) / b)


@overload
def projective_path(
    points: Iterable[ProjectivePoint[Ultra]],
) -> Iterator[tuple[ChartCoordinate[complex], ChartCoordinate[complex]]]: ...
@overload
def projective_path(
    points: Iterable[ProjectivePoint[ExactUltra]],
) -> Iterator[tuple[ChartCoordinate[ExactComplex], ChartCoordinate[ExactComplex]]]: ...


def projective_path(
    points: Iterable[ProjectivePoint[Ultra] | ProjectivePoint[ExactUltra]],
) -> Iterator[
    tuple[ChartCoordinate[complex], ChartCoordinate[complex]]
    | tuple[ChartCoordinate[ExactComplex], ChartCoordinate[ExactComplex]]
]:
    """Yield (+, −) chart coordinates and their input epsilon tangents at each sample.

    The first sample chooses the larger body denominator in each channel. A
    subsequent sample switches when the other denominator is at least twice as
    large. Coordinates in adjacent charts are reciprocals on their overlap.
    Mixing exact and numerical domains raises TypeError. No event between
    successive input samples is inferred.
    """
    previous_plus: Chart | None = None
    previous_minus: Chart | None = None
    domain = None
    for point in points:
        if domain is not None and type(point.x) is not domain:
            raise TypeError("A projective path must use one coefficient domain")
        domain = type(point.x)
        x = ExactUltra.from_approximate(point.x) if isinstance(point.x, Ultra) else point.x
        y = ExactUltra.from_approximate(point.y) if isinstance(point.y, Ultra) else point.y
        xp, xm = x.channels()
        yp, ym = y.channels()
        plus = _chart_coordinate(xp, yp, previous_plus)
        minus = _chart_coordinate(xm, ym, previous_minus)
        previous_plus, previous_minus = plus.chart, minus.chart
        if isinstance(point.x, Ultra):
            yield plus.approximate(), minus.approximate()
        else:
            yield plus, minus


@dataclass(frozen=True)
class Mobius[N: (Ultra, ExactUltra)]:
    """Invertible fractional-linear map z -> (a*z+b)/(c*z+d)."""

    a: N
    b: N
    c: N
    d: N

    def __post_init__(self) -> None:
        _same_domain(self.a, self.b, self.c, self.d)
        if isinstance(self.a, Ultra):
            unit = unit_determinant(self.a, self.b, self.c, self.d)
        else:
            unit = self.determinant().is_invertible
        if not unit:
            raise NonInvertibleError("A projective automorphism needs a unit determinant")

    def determinant(self) -> N:
        """Determinant of the stored representative. Its magnitude can underflow."""
        if isinstance(self.a, Ultra):
            a, b, c, d = as_exact(self.a, self.b, self.c, self.d)
            try:
                return (a * d - b * c).approximate()
            except OverflowError as error:
                raise NonFiniteError("Determinant exceeds binary64") from error
        return self.a * self.d - self.b * self.c

    def apply(self, value: N) -> N:
        _same_domain(self.a, value)
        if isinstance(self.a, Ultra):
            a, b, c, d, x = as_exact(self.a, self.b, self.c, self.d, value)
            try:
                return ((a * x + b) / (c * x + d)).approximate()
            except OverflowError as error:
                raise NonFiniteError("Affine image exceeds binary64") from error
        return (self.a * value + self.b) / (self.c * value + self.d)

    __call__ = apply

    def apply_projective(self, point: ProjectivePoint[N]) -> ProjectivePoint[N]:
        _same_domain(self.a, point.x)
        if isinstance(self.a, Ultra):
            a, b, c, d, x, y = as_exact(self.a, self.b, self.c, self.d, point.x, point.y)
            u, v = homogeneous(a * x + b * y, c * x + d * y)
            return ProjectivePoint(u, v)
        return ProjectivePoint(
            self.a * point.x + self.b * point.y, self.c * point.x + self.d * point.y
        )

    def __matmul__(self, other: Mobius[N]) -> Mobius[N]:
        _same_domain(self.a, other.a)
        if isinstance(self.a, Ultra):
            a, b, c, d, x, y, u, v = as_exact(
                self.a, self.b, self.c, self.d, other.a, other.b, other.c, other.d
            )
            aa, bb, cc, dd = homogeneous(a * x + b * u, a * y + b * v, c * x + d * u, c * y + d * v)
            if not unit_determinant(aa, bb, cc, dd):
                raise NonFiniteError("Composed map loses rank when rounded to binary64")
            return Mobius(aa, bb, cc, dd)
        return Mobius(
            self.a * other.a + self.b * other.c,
            self.a * other.b + self.b * other.d,
            self.c * other.a + self.d * other.c,
            self.c * other.b + self.d * other.d,
        )

    def inverse(self) -> Mobius[N]:
        # A common unit factor does not affect a projective transformation.
        return Mobius(self.d, -self.b, -self.c, self.a)


def cross_ratio[N: (Ultra, ExactUltra)](a: N, b: N, c: N, d: N) -> N:
    """(a-c)(b-d)/((a-d)(b-c)), requiring a unit denominator."""
    _same_domain(a, b, c, d)
    return ((a - c) * (b - d)) / ((a - d) * (b - c))
