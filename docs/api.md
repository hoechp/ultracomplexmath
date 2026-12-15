# API map

[Documentation](README.md) · [Getting started](getting-started.md)

Use this map to find an operation. The [contract reference](contracts.md) gives signatures,
domains, source and boundary cases for the most sensitive operations.

[Power](contracts.md#hypercomplexpower) · [Roots](contracts.md#ultraroots) · [Projective comparison](contracts.md#projectivepointequivalent) · [Flow](contracts.md#modeoperatorflow) · [Solve](contracts.md#solve) · [Coordinate derivative](contracts.md#ultrafieldpartial)

| Task | Public interface / module | Guide |
| --- | --- | --- |
| Unit polar form and lifted paths | `Ultra.polar(previous=...)`, `PolarForm.reconstruct/shifted/root` | [Polar coordinates](polar-motion.md) |
| All numerical roots | `Ultra.roots(n)`, `UltraRoots.at/representatives`, `.count`, `.strata` | [Root families](polar-motion.md#enumerate-sheets-or-sample-a-root-family) |
| Continuous two-mode flow | `ModeOperator.flow(t)`, `.flow_matrix(t)` | [Constant generators](polar-motion.md#one-differential-equation-two-physical-systems) |
| Located values and rule-defined fields | `CoordinateSpace`, `SpaceTimePoint`, `LocatedUltra`, `UltraField`; `fields` | [UltraField](fields.md) |
| Slices, grids and array exports | `FieldView`, `FieldGrid`, `.slice()`, `.sample()`, `.to_numpy()`, `.to_xarray()` | [Field views](fields.md#slices-views-and-samples) |
| External coordinate calculus | `.partial()`, `.gradient()`, `.laplacian()`, `.wave_operator()` | [Coordinate derivatives](fields.md#differentiate-coordinates-without-consuming-epsilon) |
| Surface geometry and fields | `CoordinateMap`, `ParametricSurface`, `torus`, `mobius_strip`, `SurfaceSeam`, `SeamReport` | [Surface fields](fields.md#coordinate-maps-and-surfaces) |
| Full numerical algebra | `Ultra`, `ONE`, `ZERO`, `I`, `J`, `EPS`; `core` | [Foundation](mathematics.md) |
| Closed numerical planes | `Complex`, `Binary`, `Dual`, `RootSet`; `numbers` | [Geometry](unified-geometry.md) |
| Electromagnetism in 3+1 | `MaxwellMode`, `MaxwellField`, `MaxwellState`, `periodic_maxwell_field`, `hopfion`, `exact_hopfion` | [Maxwell fields](maxwell.md) |
| Exact square-root families | `ExactUltra.square_roots()`, `ExactSquareRoots.at/representatives`, `.count` | [Rational branches](five-experiments.md#all-rational-square-roots) |
| Exact field continuation | `PolynomialCauchyField(plane, trace, normal)` | [Polynomial Cauchy data](five-experiments.md#one-pair-of-cauchy-data) |
| Projective quadric | `SegreQuadricPoint.from_projective/to_projective` | [Rulings and tangents](five-experiments.md#two-rulings-and-a-tangent) |
| Polarization | `ExactStokes.from_jones/from_coherency`, `.through`, `.interval` | [Jones and Stokes](five-experiments.md#light-and-its-observable-phase) |
| Exact coefficients | `ExactUltra`, `ExactComplex`, `ExactBinary`, `ExactDual`, `QONE`, `QZERO`, `QI`, `QJ`, `QEPS`; `exact` | [Exact arithmetic](exact-arithmetic.md) |
| Numerical formulas | `Formula`, `evaluate`, `evaluate_system`; `formula` | [Getting started](getting-started.md) |
| Exact formulas and JSON | `ExactFormula`, `evaluate_exact`, exact values' `to_json` / `from_json` | [Exact arithmetic](exact-arithmetic.md) |
| Bound/legacy expressions | `FormulaSystem`, `BoundFormula`, `Parameter`, `Calculation`, `SimpleCalculation`; `expressions` | [Compatibility](compatibility.md) |
| Numerical linear equations | `solve`, `solve_channels`, `solution_space`, `LinearSolution`; `linalg` | [Operation atlas](research/operations.md#linear-algebra-and-implicit-equations) |
| Exact matrices and solution families | `ExactMatrix`, `.solve_many`, `exact_solve`, `exact_solution_space`, `ExactLinearSolution` | [Exact arithmetic](exact-arithmetic.md) |
| Polynomials and interpolation | `Polynomial`, `ExactPolynomial`; `polynomial`, `exact_polynomial` | [Exact arithmetic](exact-arithmetic.md) |
| Intrinsic metrics and angles | `CIRCULAR`, `HYPERBOLIC`, `PARABOLIC`, `QuadraticPlane`, `PlanePolar`, `metric_dot`, `metric_project`, `metric_reflect` | [Unified geometry](unified-geometry.md) |
| Isometries | `PlaneIsometry`, plane `.rotor()` / `.cayley()` | [Unified geometry](unified-geometry.md) |
| Exact Euclidean constructions | `orientation2d`, `line_intersection2d`, `segment_intersection2d`, `barycentric2d`, `circumcircle2d`, `incircle2d` | [Unified geometry](unified-geometry.md) |
| Exact planar linkage constraints | `BarFramework2D`, `circle_intersection2d`, `CircleIntersection2D` | [Assemblies, velocities and second-order tests](four-bar.md) |
| Interacting modes | `ModeOperator`, `.from_matrix()`, `.matrix()`, `.cayley()` | [Unified geometry](unified-geometry.md) |
| Projective maps | `Mobius`, `ProjectivePoint`, `cross_ratio` | [Unified geometry](unified-geometry.md) |
| Real vectors and mechanisms | `geometry`, `Matrix`, `Joint`, `Actor`, `Freedom`, `Machine`, `Mechanism` | [Showcase](gallery/README.md) |
| Sampling and displays | `visuals.sample_curve`, `visuals.domain_color_grid`, `gui` | [Getting started](getting-started.md) |
| Integer/modular foundations | `number_theory`, `modular.ModularRing`, `modular.Residue` | [Scope](scope.md) |

`M2R` is a retained compatibility experiment, not an ordinary matrix algebra; see [compatibility](compatibility.md).

## Choose an observable deliberately

| Operation | Meaning |
| --- | --- |
| `.real`, `.i`, `.j`, … | One stored coefficient; no automatic preservation of other components |
| `.coefficients` / iteration | All eight components in the documented basis order |
| `.primal` / `.tangent` | Epsilon-free body / coefficient of epsilon, each in CS |
| `.with_tangent(seed)` | Replace the epsilon coefficient with a CS seed |
| `.real_part()` / `.imag_part()` | Project complex components while preserving split and dual structure |
| `.abs2()` | Squared complex amplitude in each split factor, including tangents |
| Numerical `.amplitude()` / `.phase()` | Real directional derivatives of modulus / local unwrapped phase; domain restrictions at zero |
| `abs(value)` for `Ultra` | Euclidean coefficient norm for diagnostics, returning a float |
| `plane.quadrance(value)` | Intrinsic circular, hyperbolic or parabolic form |
| `.channels()` | Faithful split-eigenspace coordinates; numerical conversion can lose small differences |

The core includes `Ultra.roots()` and a Fourier constructor for periodic vacuum Maxwell data with the arrays extra. General Jacobians, Hessians, ODE solvers, transforms, arbitrary constraint graphs and arbitrary-precision numerical backends remain open. The [roadmap](research/roadmap.md) distinguishes imports from proposals.

## Follow an API into a complete example

| Existing API | Demonstrated composition | Example entry point, from a checkout |
| --- | --- | --- |
| `Mobius`, `ProjectivePoint`, `.abs2()` | Ordered optical layers, s/p power and a thickness derivative | `examples.impact_models.coating_response` |
| `solve_channels` | Kirchhoff response and two log-resistance derivatives, feeding an inverse fit | `examples.impact_models.impedance_channels`, `fit_impedance` |
| `ExactMatrix.solve` | A rational three-node circuit with zero residual in all coefficients | `examples.impact_models.exact_circuit_audit` |
| `ModeOperator.from_matrix`, `.cayley` | Discrete damping through the critical point with sensitivity | `examples.impact_models.oscillator_path` |
| `ExactUltra`, `ModeOperator` | Exact differentiated dissipation and distinct nilpotent roles | `examples.impact_models.exact_damping_audit` |

These are example functions, not exported core application APIs. The [engineering guide](gallery/impact.md) defines their units and assumptions. The [formula guide](formula-compression.md) gives core-only executable snippets and explains how channel capacity is allocated: two polarizations with one derivative each, or one shared response with two derivatives.
