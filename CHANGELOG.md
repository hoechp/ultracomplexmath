# Changelog

## 0.7.1 — resolving the diagonal reading

- The field lab now distinguishes a genuine match at 90° from readings rounded to the same value at 87° and 93°. Compare four and three decimal places, inspect the model gap and track the angle in degrees or multiples of π.
- Preserve a pasted coordinate draft when the editor opens or is collapsed. Reloading the path explicitly replaces the draft.
- Check every slider position against the analytic readings and keep the original 0.7.0 download available. The numerical library and its interfaces are unchanged.

## 0.7.0 — field geometry, observation and numerical reliability

- Start from the [marked focus](docs/focus.md). Compare three planes, carry a square root around two singularities and predict what a detector can see. All [eight browser labs](docs/gallery/README.md) run offline. The desktop comparison view shares the original cosine experiment.
- Preserve small coefficients in powers, logarithms, roots and derivatives across a wider range. Reject ambiguous half turns and guard mode packing. Compare projective points including their variations. Distinguish the angular and distance tolerances of lines.
- Add `solve_channels`, `ExactMatrix.solve_many` and `ModeOperator.flow_matrix`. Reuse reductions in exact interpolation. Compute finite differences on the sampled coordinates and keep Fourier filtering independent of the vacuum constraint.
- Align formula, CLI and display behaviour. Reject implicit rounding of non-real values, guard calculator inputs and avoid partial JSON on batch failures. See the [migration guide](docs/compatibility.md) and [selected contracts](docs/contracts.md).
- Separate the [models, independent references and renderers](docs/architecture/README.md), check the public imports, verify executable documentation and generate text artifacts with portable encoding and line endings.

- Add a [two-sided optical model and a measurement plan](docs/gallery/measurements.md). Resolve the weak transmission of a long stack and test a fit with a held-out synthetic reading.
- Add source-free Maxwell fields in 3+1 dimensions, periodic Fourier initial data, observer boosts and an exact electromagnetic Hopfion. The [linked-light lab](docs/maxwell.md) shows field-line topology alongside energy transport.
- Add exact square-root families, polynomial Cauchy fields, reversible tangent-quadric coordinates and Jones/Stokes optics. Explore them with an audible two-path filter in the [five-experiment lab](docs/five-experiments.md).
- Add exact circle intersections and pinned planar bar frameworks with driven velocities and second-order compatibility. The offline four-bar lab follows both finite assemblies through their toggles.
- Preserve tiny mixed components of general numerical quotients and accept finite answers even when an intermediate channel would overflow.
- Continue a sampled projective path through mixed-channel poles, keeping coordinate and tangent in a well-scaled local chart. The offline lab includes an exact model path and an air–glass reflection experiment.
- Add a [research note for review](docs/research/central-rank.md) and independent exact checks of a proposed reduction of a full rank profile to one weighted block.
- Prove that all graded blocks have full possible rank for equal Jordan sizes and even powers in characteristic zero. Compute the total rank in closed form.

## 0.6.1 — field loops, scalar division and powered block ranks

- Draw a field loop and predict the continued square root in an offline browser lab.
- Inspect polar coordinates and root families from the CLI with `--polar` and `--roots N`.
- Round real-over-Ultra quotients at the final coefficients and reuse complex LU factors in `solve`.
- Derive a characteristic-zero block rank reduction for every positive power and classify the cubic case explicitly. Include an independent exact verification grid.

## 0.6.0 — polar geometry, winding roots and continuous dynamics

- Add unit polar coordinates, continuous two-channel phase lifts and all numerical root families, including free tangents and empty singular cases.
- Preserve small mixed sine/cosine coefficients and round non-real reciprocals from exact binary-input arithmetic.
- Add constant two-mode matrix exponentials with their first variation through critical damping.
- Introduce a browser lab for the winding root, spring and series RLC models. Link all three offline labs for direct browser use.
- Derive the second-power block rank in characteristic zero and a second proof for the first power, with rational elimination and squared-operator checks.

### Earlier investigations included in this version

- Derive and implement a closed first-power rank classification for the Toeplitz
  subproblem in Noferini's Problem 4.19, with a graph proof and aggregate defect
  formula. Publication priority is unconfirmed. The new boundary proof above extends the block classification through the second power.
- Add experimental exact cubic critical flows and a one-term Cayley correction,
  preserving independent operator and coefficient nilpotents.
- Demonstrate a guarded direct-basis reciprocal that retains tiny mixed
  components, with exact rational oracles and explicit numerical exclusions.
- Add independent rank, tensor, graph and block-exponential checks, a reproducible
  research report, counterexamples, source review and executable documentation.
  These prototypes leave the public core API and mandatory dependencies unchanged.

### Engineering applications and formula audit

- Add reproducible antireflection design/tolerance, coating-impedance inference
  and critical-damping demonstrations using existing core APIs.
- Add a fourth demonstration deriving and checking one packed linear solve for
  a complex response and two first variations, with an explicit internal cost model.
- Add four scientific figures and an offline, responsive four-tab engineering
  lab with thickness/angle, measurement-band, damping and derivative-step controls.
- Verify independent Fresnel and circuit references, exact rational residuals,
  differentiated energy dissipation, critical sensitivities and time convergence.
- Record source hashes, model parameters, synthetic-noise settings and measured
  per-output errors in the full render report, including small-channel roundoff.
- Revise documentation navigation, application status and roadmap; add executable
  formula guidance. Core algebra and mandatory dependencies are unchanged.

## 0.5.0 — independent space/time fields, unpublished on PyPI

- Add immutable real coordinate spaces and points, with 3+1 defaults, 0–n
  spatial axes, optional time and independently usable `LocatedUltra` values.
- Add rule-defined `UltraField`, safe formulas, pointwise arithmetic, explicit
  coordinate maps, slices retaining full locations and bounded/streamed sampling.
- Add optional NumPy/xarray exports with named axes and all eight coefficients.
- Add coefficient-preserving real-coordinate derivatives, analytic first-partial
  hooks, Cartesian Laplacian and a flat-space wave operator; preserve existing
  epsilon sensitivities without reusing them as spatial differentiation seeds.
- Add static parametric torus/Möbius surfaces, induced metrics, tangent gradients,
  Laplace–Beltrami, midpoint area quadrature and coefficientwise seam diagnostics.
- Allow Ultra division to dispatch to compatible reflected container operations,
  matching the existing addition/multiplication protocol; scalar laws are unchanged.
- Add field/surface regression tests, executable guidance, reproducible spatial
  and surface figures, a time-slice animation and a report with seam/area checks.
- Document the distinct homogeneous wave and inhomogeneous sensitivity equations,
  Möbius transition laws and limits of possible physical interpretations.

### Geometry-first research carried forward

- Reframe the overview around circular, hyperbolic and parabolic geometry.
- Derive the full unit polar form, its branch lattice, the EPH classification
  of real 2×2 generators and the projective tangent-quadric interpretation.
- Connect finite dual shear, damping, optical cells, polarization and field
  equations; distinguish scalar multiplication from operator composition.
- Add reproducible rational/numerical research checks to CI and prioritize
  missing polar, incidence, field-analysis and independent-direction APIs.

## 0.4.0 — focused scope and renewed research, unpublished on PyPI

- Rebuild the README and documentation around a clear entry point, current APIs,
  exact geometry, reproducible showcase and a separate research agenda.
- Compare all seven combinations of complex/split-complex/dual algebra across
  fourteen operation domains; prioritize exact constraints, rational powers,
  stable higher derivatives, critical dynamics and transfer networks.
- Fix exponential channel cancellation that erased small mixed coefficients;
  test bicomplex second/third-derivative probes and compensated large inputs.
- Add reproducible exact symplectic/projective checks and exhaustive F2 algebra
  experiments. Document remaining inverse/log accuracy and rational-root gaps.
- **API removal:** separate classification, clustering, association rules,
  concept hierarchies, textbook RSA and their GUI/examples into the independent
  `philipp-algorithm-experiments` source package. Integer/modular foundations stay.
- Move mathematical legacy fixtures under tests; preserve historical migration
  records through immutable Git links. Add documentation/snippet and probe CI.

## 0.3.0 — exact coefficients and unified geometry, unpublished on PyPI

- Fix integer exponent rounding before dispatch, including the closed types:
  `I ** (2**53 + 1) == I`, and preserve arbitrarily large positive/negative ints.
- Keep complex integer powers independent of the chosen logarithm branch,
  including powers of zero; validate branch types consistently.
- Fix scale-dependent normalization/projection in vectors, closed types and
  formulas; retain tiny angles; avoid false split-polar and vector-angle
  singularities from squaring extremely small or large lengths.
- Make closed-type scalar and root-degree bool rejection consistent with Ultra.
- Add Fraction-backed ExactUltra, ExactComplex, ExactBinary and ExactDual with
  exact arithmetic, unit detection, inverses, rational principal square roots,
  tangent operations and lossless rational coefficient JSON representation.
- Add exact decimal formulas and `--exact` CLI; numerical conversion is explicit.
- Add exact matrices, complete rational solution families, polynomial algebra,
  calculus, interpolation and Hermite interpolation.
- Add explicit circular/hyperbolic/parabolic metrics, sectors, angle parameters,
  rational Cayley factors, affine isometries, reflections and homogeneous matrices.
- Add exact orientation, line/segment intersections, barycentric coordinates,
  circumcircles and winding-independent incircle predicates.
- Add coupled ModeOperator composition/inversion and exact Cayley maps across
  the elliptic/parabolic/hyperbolic transition, including parameter sensitivities.
- Add Möbius transformations, unimodular projective points and cross ratios
  over both numerical and exact eight-dimensional values.
- Add derivative-preserving numerical amplitude, phase, real/imaginary parts
  and intensity; make these measurements available to numerical formulas.
- Add 186 tests, an executable exact-geometry demonstration and a reproducible
  figure; update the research backlog with implemented and remaining scope.

### Visual laboratory carried forward from the previous development snapshot

- Add six reproducible figures, a coupled-mode animation and an offline HTML lab.
- Revisit the original cosine maps and Euler curves with the migrated engine.
- Visualize hypercomplex angles, eight coefficient traces and nine Newton basins.
- Demonstrate two coupled modes and their parameter derivatives in one exponential.
- Document the mathematics, sample grids and color encodings; add independent checks.
- Restore the original cosine color mapping and domain; add a direct comparison
  of hyperbola, circle and line slices through the three cosine functions.
- Add travelling waves, planar robot inverse kinematics and interference-based
  parameter reconstruction, with four figures, two animations and scalar oracles.
- Use channel-specific dual seeds to obtain both robot Jacobian columns in one
  evaluation; use source-field derivatives to fit noisy intensity measurements.

## 0.2.0 — complete feature migration, unpublished on PyPI

- Restore closed Complex/Binary/Dual types, roots, branches and geometric APIs.
- Add coordinates, vectors, lines, matrices and the historical M2R experiment.
- Add joint/actor/mechanism trees with freedoms, cycle checks and axis mode.
- Add rectangular/free/inconsistent systems and polynomial interpolation.
- Restore legacy expression syntax, live shared parameters and formula systems.
- Migrate integer/RSA exercises, modular rings, all five clustering methods,
  conditional classification, association rules and concept hierarchies.
- Replace applets/Swing with interactive desktop formula, domain, vector,
  clustering and mechanism explorers; keep plotting optional.
- Add deterministic regressions, compiled Java geometry fixtures and a checked
  inventory for all 74 Java sources and 11 ancillary files.
- Preserve the historical README and document all deliberate API differences.

## 0.1.0 — prepared, unpublished

- Port the eight-component algebra to immutable, typed Python values.
- Replace the 127-factor inverse and approximate logarithm with channel calculus.
- Correct powers of zero and nilpotents; expose zero divisors and domain errors.
- Implement elementary, trigonometric, hyperbolic and inverse functions.
- Add restricted formula parsing, dependency evaluation and square linear solves.
- Add a command-line calculator and optional static plotting examples.
- Add reproducible tests, developer lock files, package build and CI configuration.
- Record the Java baseline, reproduced failures and every source file's migration status.
- License the migration under 0BSD as requested by the original author.
