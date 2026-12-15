# Compatibility and conventions

[Documentation](README.md) · [History](history.md) · [Scope changes](scope.md)

## Moving from 0.6.1 to 0.7.0

The package retains all previously listed [top-level names](architecture/README.md).
The following inputs and numerical decisions deserve a check when upgrading.
The [method reference](contracts.md) gives individual signatures and boundary cases.

| If you used | What to check in 0.7.0 |
| --- | --- |
| Non-real arguments to `round`, `floor` or `ceil` in a formula | Select the real coefficient explicitly, for example `floor(re(z))`. Nearest-integer ties for `round` go towards positive infinity. |
| Chained superscripts or constant overrides in calculators | Write the intended power explicitly, for example `z^23` or `(z^2)^3`. Rename bindings that would shadow constants. Calculator exponent guards apply independently of Python's integer powers. |
| Half turns in a sampled path | Add an intermediate point to select a direction. A half turn within the documented roundoff margin now raises `DomainError`. Undersampled whole turns can still be invisible. |
| `ProjectivePoint.equivalent` | Numerical comparisons use chordal distances for the body and compare both projector variations. A common invertible scale should leave the decision unchanged. Exact comparisons retain the cross-product test. |
| `Line.closest_points` or `.intersection` | Set `angular_tolerance` for the sine of the angle between directions. The intersection distance tolerance remains in coordinate units. |
| `ModeOperator.from_matrix` or `.flow` | A coefficient that cannot survive packing can now raise `NonFiniteError`. Keep separate matrix entries or call `.flow_matrix(t)` before applying a projection. |
| Small derivatives of linear systems | For independent channel outputs use `solve_channels`. For coefficients of a single algebra element use `solve`. The two representations can lose different small components. |
| `UltraField.partial` | Choose a step in the coordinate's units. Invalid scales and coincident stencil points are rejected. Compare two step sizes on smooth input. |
| Periodic Maxwell input in earlier development snapshots | `atol` applies to real harmonic amplitudes. Use `divergence_atol` for a separate bound on the longitudinal amplitude. The constraint is checked before filtering. |
| Figure generators | Default output directories for the four archived series have moved to `build/`. Pass `--output` to choose a destination. New reports include a nested environment record and an expanded source list. |
| Scripted CLI and GUI runs | JSON output is staged so a failing batch leaves no partial array. Select a view explicitly when relying on an old GUI default. The comparison view starts from the same cosine on three planes. |

```python
from ultracomplexmath import ONE, EPS, J, evaluate, solve, solve_channels

assert evaluate("floor(re(2.1+i))") == 2 * ONE
assert evaluate("round(-1.5)") == -ONE
z = ONE + J * EPS
assert solve([[ONE]], [z]) == (z,)
assert solve_channels([[ONE]], [z]) == (((1, 1), (1, -1)),)
```

## Values and geometry

- `Binary` means split-complex (`j²=1`). `Dual` means `eps²=0`; neither is a renamed complex number.
- Embed closed values with `.to_ultra()` when combining algebras. Mixed closed-type arithmetic is rejected to prevent accidental coordinate reinterpretation.
- `Ultra` stores finite binary64 coefficients; large integer coefficient literals can round. `ExactUltra` stores Fractions and rejects implicit float/complex conversion. Python integer exponents retain their full value in both backends.
- Exact `==` describes stored value identity; numerical `isclose` is a separate tolerance operation. Do not infer a geometric equivalence from storage equality.
- Historical `length`, display colors and coefficient-vector angles are Euclidean visualization conventions. Intrinsic forms, sectors and angles live in `plane_geometry`.
- `plane.angle_between(start,end)` is directed from start to end. Historical closed-type `.angle_to()` conventions remain as implemented; do not substitute one API for the other without checking the meaning.
- Numerical `.phase()` uses principal body phase but a local unwrapped tangent. It does not unwrap a sampled path.

## Expressions

`Formula` and the default CLI use explicit multiplication and a restricted AST. `Calculation`, `SimpleCalculation` and `--legacy` retain the original expression conventions, including implicit multiplication and word operators. `FormulaSystem` supplies dependency-bound expressions. The exact parser is separate and preserves decimal source literals. Calculator resource limits do not constitute process isolation for hostile workloads.

## M2R is an experiment

`M2R` canonicalizes a real 2×2 matrix into a complex, split or dual representative after each operation. It discards the similarity basis; its repeated composition is **not associative**. It is retained because the elliptic/hyperbolic/parabolic classification is related to this project's mathematics and old fixtures exercise it. Use `Matrix`, `ExactMatrix` or `ModeOperator` for ordinary composition. A basis-retaining canonical-form interface is a future task, not a property of `M2R`.

## 0.4.0 removals

General clustering, classification, association rules, concept hierarchies and RSA exercises have moved out of this package. Their old imports and two GUI modes are deliberately removed. See the [complete separation map](scope.md). Integer and scalar modular foundations remain.

## Historical regression evidence

Tests retain independently captured mathematical outputs from the Java implementation in `tests/fixtures`. Corrections to mathematical defects are intentional departures from those old outputs, not compatibility failures. The old migration inventory is archived through immutable Git links; it is no longer a requirement that unrelated exercises ship in the algebra package.
