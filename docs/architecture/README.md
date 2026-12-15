# How to add an experiment

Start with a prediction and a way to prove it wrong. In the [focus experiment](../focus.md), an algebraic path predicts which sign changes. A second calculation follows a real electric ellipse. A path around **both** points distinguishes an unchanged mark from an unchanged square root. Sampling the first loop only twice exposes a failure of the observer.

## Choose a home

| Responsibility | Example | Rule of thumb |
| --- | --- | --- |
| Algebra or geometry | [Core arithmetic](../../src/ultracomplexmath/core.py), [polar lift](../../src/ultracomplexmath/polar.py), [Maxwell field](../../src/ultracomplexmath/maxwell.py) | A package operation needs an explicit domain, a failure mode and tests that make sense without one particular scene. |
| Model | [Loop](../../examples/loop_model.py), [optical and circuit models](../../examples/impact_models.py), [gallery equations](../../examples/gallery_models.py) | State the channel order, units, meaning of the seed and controllable parameters. Scalar models must import without a plotting stack. |
| Independent calculation | [Electric readout](../../examples/focus_readout.py), [application references](../../examples/application_references.py), [engineering references](../../examples/engineering_references.py) | Change the method or representation. A second call to the same numerical path can check wiring, but cannot independently check that path. |
| Data and views | [Datasets](../../examples/impact_data.py), [HTML catalogue](../../examples/_labs.py), [plotting](../../examples/_plotting.py) | Keep model sampling separate from layout. Plotting is optional. Reuse the ordered [projectors](../../examples/_channels.py) in examples. |
| Evidence | [Loop probe](../../tools/loop_probe.py), [tests](../../tests/test_loop_experiment.py) | Check both a regular case and one that exposes the limit. Label exact equalities, sampled bounds and conjectures separately. |

A new offline lab needs one catalogue entry, a path through the gallery, an HTML template and a `render(output)` entry point. Keep the script and data embedded. Generate the set with `python -m examples.labs`. The [gallery check](../../tools/check_labs.py) treats changes to the shell separately from numerical comparisons. Keep a working link from old file names when moving material.

## Library boundaries

The top-level package is a typed façade. The [export manifest](../../tests/fixtures/public-api.json) records the owning module of each name, including the 105 names from [the previous checkout](https://github.com/hoechp/ultracomplexmath/tree/f76a0c3af13ddbfad9881394cdeeca92431774c8) and the additional `solve_channels`. The installed-wheel check verifies object identity, version and `py.typed` outside the source tree.

The [import graph](imports.json) records direct module imports and deferred or type-only imports separately. The former are acyclic. Two shortcuts intentionally point back to a higher layer.

- `Ultra.polar` and `Ultra.roots` load the phase and root adapter on demand. Numerical roots compute the variation as a ratio of integers representing the binary inputs. They have no dependency on the exact-number model.
- `Hypercomplex.parse` loads the expression adapter for the historical language. A new evaluator should enter through its own grammar.

The [vector primitives](../../src/ultracomplexmath/_vectors.py) are shared by geometry, plane conversions and formulas. Their existing names in `geometry` and their `DomainError` behaviour are retained. The [architecture test](../../tests/test_architecture.py) checks for other cycles, including local imports. Run `python -m tools.imports` after changing imports. Use `--write` to inspect an intentional graph change in the diff.

See [what the shorter equation costs](costs.md), the [contribution checks](../../CONTRIBUTING.md) and [documentation map](../README.md).
