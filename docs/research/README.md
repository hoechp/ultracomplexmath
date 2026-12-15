# Research agenda: the full union in use

[Documentation](../README.md) · [Geometric structure](geometric-structure.md) · [Generator dictionary](notation.md) · [Operation atlas](operations.md) · [Applications](applications.md) · [Roadmap](roadmap.md) · [Evidence](references.md)

How far can one number take us from a calculation at a point to a prediction about an entire path? Start with [the marked focus](../focus.md). A choice of sign can survive continuation and disappear when you measure a single ellipse. Compare [what is observed and what is coupled](observation.md).

The [geometry inside the full union](geometric-structure.md) follows the three commuting generators through polar coordinates, critical motion, optical cells and a tangent quadric. The [operation atlas](operations.md) organizes questions by domain. The [roadmap](roadmap.md) records the implemented subset, linked tests and remaining decision for each question.

Three independent investigations concern [weighted block ranks, a critical flow and a numerical reciprocal](novelty.md). The rank notes cover [power one](first-power-rank.md), [boundary moments through power two](boundary-rank.md), [every positive power blockwise](higher-power-rank.md) and [equal sizes at even powers](equal-even-rank.md). A separate [research note for review](central-rank.md) proposes a reduction of the full profile to one window. The derivations and verification ranges are stated separately from publication priority.

## The strongest findings

| Finding | Why it matters | Present status |
| --- | --- | --- |
| Every invertible value has a full eight-parameter polar form | Common scale, reciprocal stretching, two phases and four shear coordinates compose coherently | Derived, with a coupled phase lattice; bounded reconstruction checks; [polar API and winding continuation](../polar-motion.md) shipped |
| Real nonscalar 2×2 generators have complex, split or dual type | Underdamping, overdamping and critical damping belong to one continuous family | Classification, rational checks and a physical damping demo with convergence; [constant-generator flow](../polar-motion.md) with first variations shipped |
| Two different shears can compose into rotation or hyperbolic motion | Lens/propagation order and critical transitions reveal a connection between the geometries | Exact optical-cell checks; general composition uses existing operators, not scalar multiplication |
| The projective line is the tangent bundle of a complex quadric | The full union has a shared surface with two line families and tangent directions | Derived through chart transitions, with a [reversible exact coordinate map](../five-experiments.md#two-rulings-and-a-tangent) |
| `i*j` is a second commuting imaginary unit | CS supports bicomplex finite-step second derivatives; epsilon can add a mixed third derivative | Derived and checked; exponential cancellation fixed; other primitives need componentwise accuracy work |
| Rational geometry extends naturally into dynamics | Cayley maps can preserve geometric forms and first variations exactly over Q | Existing API, new symplectic/reversibility checks; no general integrator yet |
| Optics, wave interfaces and impedance share transfer geometry | Phase, opposing directions, projective ratios and sensitivities can use one operator framework | Small optical-stack and impedance-fit demos implemented; reusable physical components and stable scattering composition remain open |
| Projective boundaries are richer than one infinity | Mixed charts retain valid states when neither full coordinate is a unit | Sampled chart continuation and exact tangent-quadric incidence are available |
| Thermodynamic response is a strong additional candidate | Derivatives of a potential link pressure, response and parameter sensitivity | Established external multicomplex precedent; stable higher-derivative primitives are needed first |
| Modular coefficients reveal different behavior | Characteristic two turns body generators into extra nilpotents | Derived and exhaustively checked in a 256-element probe; no public backend yet |

These are opportunities grounded in algebra and existing literature. No mathematical novelty, universal superiority or engineering readiness is inferred merely from combining the generators.

## What to build first

1. **Resolve a hidden sign.** Compare an initial prediction with an independent readout. Identify the smallest new observation that removes an ambiguity. Track the gain, offset and sampling assumptions explicitly.
2. **Choose a measurement before fitting.** In [the engineering lab](../gallery/impact.md), vary the available frequencies before changing the model. Compare a local covariance prediction with a withheld observation.
3. **Test a different representation.** Where an eight-coefficient value is ill-conditioned, measure the error of [independent channels](../formula-compression.md) against the original observable. Include [the computational cost](../architecture/costs.md).

Read [applications](applications.md) for the model assumptions, [experiments](experiments.md) for bounded checks and [the roadmap](roadmap.md) for priorities.

## Read the claims precisely

- **Implemented:** a callable interface and tests exist here.
- **Verified experiment:** a bounded script checks the stated example; it is not a production API.
- **Derived:** a mathematical consequence of explicit assumptions.
- **Proposed:** implementation and application validation remain necessary.

The operation atlas examines C, S, D, CS, CD, SD and CSD in every domain. Split eigenspaces give a faithful representation of the union. Geometric interpretation additionally carries the forms, involutions and chosen transformation actions; numerically, these coordinates can also lose tiny mixed components on reconstruction.
