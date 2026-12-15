# Prioritized implementation roadmap

[Research](README.md) · [Operation atlas](operations.md) · [Applications](applications.md) · [Evidence](references.md)

The next question is how much of a path through a field can be recovered from observations. The [marked focus](../focus.md) provides a complete first example. Two different return factors can produce the same observed position. To distinguish them, specify a second observation and its precision.

## Correctness before new promises

Measure errors in the quantity being used. Test a branch on both sides of its cut, an invariant under rescaling and a vanishing component by itself. A small global residual can conceal a lost direction. The [numerical regressions](../../tests/test_correctness_regressions.py), [field tests](../../tests/test_field_contracts.py) and [linear-system cases](../../tests/test_linear_contracts.py) fix concrete failures. They leave room for broader conditioning studies.

## Work packages

This table is the status record for the nineteen original questions. A version identifies the implementation of the stated subset. **Core** is installed code. **Example** requires a checkout. **Probe** is a bounded calculation. The last column is future work and gives a way to evaluate it. The [status check](../../tests/test_roadmap.py) resolves every named entry point and checks the linked test source.

| ID | Current scope | Entry point | Evidence | Next decision and test |
| --- | --- | --- | --- | --- |
| G01 | Core 0.7.0 · Selected branch, reciprocal, product, logarithm and trig repairs | `Ultra.log` | [Small components](../../tests/test_component_accuracy.py) | Compare near-zero special functions against high-precision references by coefficient across cuts and underflow. |
| G02 | Core 0.7.0 · Integer powers and rational square roots | `ExactUltra.square_roots` | [Exact families](../../tests/test_five_experiments.py) | Specify rational higher roots, including 8, negative odd powers, reciprocals and irrational exclusions. |
| G03 | Core 0.3.0 · Distinct rational and numerical types | `ExactUltra.approximate` | [Conversion](../../tests/test_exact.py) | Require a real coefficient-domain use case before generalizing. Preserve JSON and reject implicit rounding. |
| G04 | Core 0.7.0 · Pinned planar bars, velocities and accelerations | `BarFramework2D.acceleration_for` | [Toggles](../../tests/test_exact_framework.py) | Follow an algebraic assembly through a singularity and compare infinitesimal with finite motions. |
| G05 | Core 0.6.0 · Constant generator flow. 0.7.0 adds direct matrix output | `ModeOperator.flow`, `ModeOperator.flow_matrix` | [Critical and oscillatory cases](../../tests/test_polar_motion.py) | Compare time-dependent operators with a separate integrator and check order. Scalar series helpers are internal. |
| G06 | Core 0.3.0 · Explicit seeds and first variations | `Ultra.with_tangent`, `Ultra.abs2` | [Independent directions](../../tests/test_loop_experiment.py) | Specify derivative directions and domains for a Jacobian or a mixed step. Compare the full error curve with an analytic result. |
| G07 | Core 0.7.0 · Sampled phase lifts and automatic projective chart selection | `Ultra.polar`, `projective_path` | [Charts and reversals](../../tests/test_projective_path.py) | Detect unresolved motion between samples under explicit speed bounds. A derivative-aware two-input arctangent remains open. |
| G08 | Core 0.7.0 · Exact circle intersections and tangent quadric coordinates | `circle_intersection2d`, `SegreQuadricPoint.from_projective` | [Incidence](../../tests/test_five_experiments.py) | Test general conic degeneracies and noncommuting pose composition separately. |
| G09 | Core 0.3.0 · Rational polynomial arithmetic and Hermite interpolation | `ExactPolynomial.hermite` | [Eight right-hand sides](../../tests/test_linear_contracts.py) | For nonunit leading coefficients give solvability and nonuniqueness examples before specifying division. |
| G10 | Core 0.7.0 · Internal complex LU reuse, direct channel output and exact multiple right-hand sides | `solve_channels`, `ExactMatrix.solve_many` | [Linear contracts](../../tests/test_linear_contracts.py) | Compare public factor reuse and condition diagnostics to the [explicit baseline](../architecture/costs.md) on adversarial systems. |
| G11 | Probe 0.4.0 · One finite algebra and scalar modular arithmetic | `modular.ModularRing` | [Integer inputs](../../tests/test_integer_foundations.py) | Check an eight-component backend exhaustively on small rings. Derive separate rules in characteristic two. |
| G12 | Core 0.5.0 · Surface integration. 0.7.0 adds periodic Maxwell Fourier input | `ParametricSurface.integrate`, `periodic_maxwell_field` | [FFT reconstruction](../../tests/test_maxwell.py) | Test dense inverse transforms and convergence. General transform and contour libraries remain open. |
| G13 | Core 0.5.0 · Optional grid export | `FieldGrid.to_numpy`, `FieldGrid.to_xarray` | [Axes and shapes](../../tests/test_fields.py) | Specify dtype, units and return policy before introducing general batched operations. |
| G14 | Example 0.7.0 · Layer optics, experimental design, impedance and critical damping | `examples.impact_models.impedance_channels`, `examples.measurement_plan.design` | [Third reading](../../tests/test_measurement_plan.py) and [independent models](../../tests/test_impact_models.py) | Repeat with spectral calibration uncertainty and correlated noise. Device data would be a separate validation. |
| G15 | Core 0.6.0 · Numerical nth roots. 0.7.0 adds rational square-root families | `Ultra.roots`, `ExactUltra.square_roots` | [Sheets](../../tests/test_polar_motion.py) | Keep singular tangent families explicit in any extension to exact higher roots. See G02. |
| G16 | Core 0.6.0 · Unit polar form, coupled phase lattice and singular strata | `PolarForm.reconstruct`, `UltraRoots.strata` | [Extreme scales](../../tests/test_supported_ranges.py) | Bound phase resolution for long paths and distinguish approach to a zero divisor from crossing it. |
| G17 | Core 0.7.0 · Coherency, Stokes, tangent charts and Maxwell observers | `ExactStokes.through`, `MaxwellState.boosted` | [Null and near-null fields](../../tests/test_observer_and_scale.py) | Compare observable and hidden phases under explicit reality, calibration and polarization constraints. |
| G18 | Core 0.7.0 · Polynomial Cauchy data for three planes and transverse vacuum waves | `PolynomialCauchyField`, `MaxwellMode.traveling` | [Three planes](../../tests/test_five_experiments.py) | Study characteristic boundaries and variable media. The current specializations do not solve general PDEs. |
| G19 | Example 0.7.0 · Separate square-zero operator and coefficient | `ModeOperator.from_matrix` | [Mixed product](../../tests/test_loop_experiment.py) | Preserve the mixed term of two independent directions. Check what happens when sensors observe only one of them. |

## Suggested sequence

1. **Observe the hidden sign.** In [the field experiment](../focus.md), vary the noise, start phase and observation plane separately. Find exactly which observations distinguish all four return factors. G07, G16 and G17 set the boundaries.
2. **Fit a second thickness.** The [optical example](../gallery/measurements.md) fits one scale and a background and checks for drift in a second scale. Explore a fourth reading, reserving one setting for testing the enlarged fit. G10 and G14 determine whether the experiment is informative.
3. **Keep the algebra and observation distinct.** In [the channel experiment](observation.md), couple an explicit pair of amplitudes and test a change of basis before comparing projections. G05, G06 and G19 rule out reusing the same nilpotent for two independent perturbations.

For the separate matrix-function investigation see [exact block ranks](higher-power-rank.md), the [proposed profile reduction](central-rank.md) and [the equal-size even-power family](equal-even-rank.md). Computational checks and project proofs have distinct roles. Independent specialist review and publication priority remain open.

## Decisions that remain explicit

- Order, floor and remainder require a specified real projection or a restricted input domain.
- A rational result and a numerical approximation have different closure rules.
- A finite step, a first variation and an independent mixed derivative answer different questions.
- An algebraic coefficient is not a spatial coordinate. Rotations of physical frames may require noncommuting operators.
- Compare costs only for equal requested outputs and accuracy.
