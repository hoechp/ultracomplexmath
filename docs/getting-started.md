# Getting started

[Documentation](README.md) · [API map](api.md) · [Showcase](gallery/README.md)

## Install from the repository

Use Python 3.12 or later. [Try the offline experiments](gallery/README.md) with no Python installation, or install the core from a checkout. This project has no PyPI release.

```sh
git clone https://github.com/hoechp/ultracomplexmath.git
cd ultracomplexmath
```

**Linux or macOS**

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
python -m ultracomplexmath --exact "(1/3+i+j+eps)^3" --json
```

**PowerShell on Windows**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m ultracomplexmath --exact "(1/3+i+j+eps)^3" --json
```

For the examples below, `python` means the interpreter in this environment. On Windows use the full path above or activate it with `.\.venv\Scripts\Activate.ps1`. The mathematical core uses the standard library. The [examples](gallery/README.md) and [verification tools](../CONTRIBUTING.md) are separate checkout directories.

## Choose coefficients, then geometry

| Need | Full algebra | Closed two-dimensional types |
| --- | --- | --- |
| Transcendental functions and numerical models | `Ultra` | `Complex`, `Binary`, `Dual` |
| Exact integers and fractions | `ExactUltra` | `ExactComplex`, `ExactBinary`, `ExactDual` |

`Binary` is the split-complex algebra; it does not mean a binary coefficient format. Numerical and exact values are separate types. Cross from exact to numerical explicitly with `.approximate()`.

```python
from fractions import Fraction as F
from ultracomplexmath import Ultra, ExactUltra, I, J, EPS, QI, QJ, QEPS

z = Ultra(real=2, i=0.5, j=0.25, eps_ij=1)
assert z.exp().log().isclose(z)  # This example stays on the principal sheets.
assert I * I == Ultra(-1)
assert J * J == Ultra(1)
assert EPS * EPS == Ultra()
q = ExactUltra(2, i=F(1, 2), j=F(1, 4), eps_ij=1)
assert q.approximate() == z
assert (QI + QJ + QEPS) ** 2 == 2 * QI * QJ + 2 * QEPS * (QI + QJ)
```

The constructor order is `(real, j, i, ij, eps, eps_j, eps_i, eps_ij)`; named arguments are easiest to read. Closed values embed with `.to_ultra()`. Different closed algebras are not silently reinterpreted as one another.

## Evaluate formulas

```sh
python -m ultracomplexmath 'cos(i+j+eps)'
python -m ultracomplexmath 'log(1+i)' --json
python -m ultracomplexmath --exact '0.1+0.2-0.3'
python -m ultracomplexmath --exact '(1/3+i)^2' --json
```

`evaluate()` and `evaluate_exact()` provide the same calculators in Python. Use explicit multiplication. `^` is accepted as exponentiation. Exact decimal literals are parsed as fractions. Python's expression `1/3` is already a float, so use `Fraction(1,3)` in exact Python code. `--legacy` selects the separate compatibility formula grammar and cannot be combined with `--exact`.

## Propagate a first variation

```python
import math
from ultracomplexmath import Ultra

x = Ultra.dual(0.7, 1)
y = x.sin() * x.exp()
assert math.isclose(y.real, math.sin(0.7) * math.exp(0.7))
assert math.isclose(y.eps, (math.sin(0.7) + math.cos(0.7)) * math.exp(0.7))
```

For full algebra values, `.primal`, `.tangent` and `.with_tangent(seed)` expose the epsilon extension. It is exact first-order algebra, evaluated with the chosen coefficient arithmetic. It does not assert that a finite parameter change has no higher-order remainder. [Higher derivatives](research/experiments.md#mixed-higher-derivatives) require additional care.

## Construct exact geometry

```python
from fractions import Fraction as F
from ultracomplexmath import CIRCULAR, PlaneIsometry, line_intersection2d

motion = PlaneIsometry(CIRCULAR.cayley(F(1, 2)), CIRCULAR.exact(2, 1))
point = CIRCULAR.exact(3, F(1, 7))
assert motion.inverse()(motion(point)) == point
assert line_intersection2d((0, 0), (3, 2), (1, 0), (0, 1)) == (F(3, 5), F(2, 5))
```

The [geometry guide](unified-geometry.md) extends the same interface to boosts, shears, exact predicates, coupled operators and projective maps.

## Compose the directions

Compose a rotation, a boost, a relative phase and a shear. Each factor is the exponential of a commuting term.

```python
from ultracomplexmath import I, J, EPS, Ultra

rotation = (I * 0.6).exp()
boost = (J * 0.35).exp()
relative_phase = (I * J * 0.2).exp()
v = Ultra(real=0.4, j=-0.2, i=0.1, ij=0.3)
shear = (EPS * v).exp()
value = 2 * rotation * boost * relative_phase * shear
assert value.isclose(2 * (I * 0.6 + J * 0.35 + I * J * 0.2 + EPS * v).exp())
```

For rational data a Cayley parameter yields a point on the circle with no rounding. Decimal literals in the exact formula grammar are rational too.

```python
from fractions import Fraction as F
from ultracomplexmath import CIRCULAR, QI, QJ, QEPS, QONE, evaluate_exact

rotation = CIRCULAR.cayley(F(1, 2))
assert rotation == CIRCULAR.exact(F(3, 5), F(4, 5))
x = QONE + QI / 3 + QJ / 7 + QEPS / 11
assert x * x.inverse() == QONE
assert evaluate_exact("0.1 + 0.2 - 0.3") == 0 * QONE
```

## Explore and reproduce

From the repository root, the installed core suffices for the first two demonstrations and the offline focus lab.

```sh
python -m examples.automatic_differentiation
python -m examples.exact_geometry
python -m examples.labs --only field-loops --output build/labs
```

To generate plots or use the desktop explorer, install the plotting extra first.

```sh
python -m pip install -e ".[plot]"
python -m examples.exact_geometry --plot --output build/geometry.png
python -m examples.gallery --quick --output build/gallery
python -m examples.applications --quick --output build/applications
ultracomplex-gui --view compare --formula "cos(x)"
ultracomplex-gui --view domain --plane split --formula "exp(x)" --components 1,3 --output build/domain.png
```

`compare` synchronizes the input domain in the complex, split-complex and dual planes. The default projection shows the matching output pair in each plane. A fixed pair such as `1,3` projects onto the `j` and `ij` coordinates. The explorer reports undefined samples. A plot with no valid samples cannot be exported as a successful calculation. Other views include `components`, `paths`, `vectors` and `mechanism`. Use `--output figure.png` for a headless render.

Install `python -m pip install -e ".[arrays]"` for [sampled Maxwell data](maxwell.md#start-with-sampled-electric-and-magnetic-fields) and array exports. See the [gallery](gallery/README.md) for all eight standalone HTML experiments.

## Interpret errors

- `NonInvertibleError`: a divisor has a zero body in at least one split eigenspace. A nonzero value can still be a zero divisor.
- `DomainError`: the selected function, branch or coefficient domain cannot supply the result; for example an irrational square root in the rational backend.
- `SingularSystemError` / `InconsistentSystemError`: a unique linear solution does not exist / no solution exists. Use a solution-space API to inspect free families.
- `NonFiniteError` or numeric overflow: the numerical calculation left the supported finite range.

No global ordering, full-algebra floor or universal geometric angle is invented. Choose an intrinsic geometry, a real scalar projection or a documented observable.
