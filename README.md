# Ultracomplex Math

**An electric vector traces an ellipse. Mark one focus. Walk around a point of circular polarization and come back to the same field. Which focus carries your mark?**

[**Try the experiment in your browser**](https://rawcdn.githack.com/hoechp/ultracomplexmath/d4ce0f160fa5914ee590ed64b35ce7696c512920/docs/gallery/field-loops.html) · [Download all eight labs · 0.7.0 ZIP](https://raw.githubusercontent.com/hoechp/ultracomplexmath/d4ce0f160fa5914ee590ed64b35ce7696c512920/docs/downloads/ultracomplexmath-labs-0.7.0.zip) · [Derive the result](docs/focus.md) · [Open all eight labs](https://rawcdn.githack.com/hoechp/ultracomplexmath/d4ce0f160fa5914ee590ed64b35ce7696c512920/docs/gallery/index.html)

[![On the path around +1 the mark moves from 20% to 80% of a diameter from the right edge. The starting and ending ellipses coincide.](docs/gallery/assets/focus.svg)](https://rawcdn.githack.com/hoechp/ultracomplexmath/d4ce0f160fa5914ee590ed64b35ce7696c512920/docs/gallery/field-loops.html)

Try **Both** next. Each square root changes sign. Will the mark switch sides again? To run offline, extract the ZIP and open `index.html`. The experiments need no server or installation.

## See the union at work

Philipp Kolodziej's [original experiment](docs/history.md) started with one cosine in three planes. Replace the unit in $\cos(x+uy)$ and the same series gives hyperbolic growth, bounded oscillation or an exact first variation. [Move one point through all three maps](https://rawcdn.githack.com/hoechp/ultracomplexmath/d4ce0f160fa5914ee590ed64b35ce7696c512920/docs/gallery/field-loops.html#origins).

Now **multiply the units**. Together with 1 they give eight real directions in one commutative number.

$$
i^2=-1,\qquad j^2=1,\qquad \varepsilon^2=0
\qquad\longrightarrow\qquad
1,\ j,\ i,\ ij,\ \varepsilon,\ \varepsilon j,\ \varepsilon i,\ \varepsilon ij.
$$

In the ellipse, **i** keeps phase. **j** separates two circular components into the channels $\zeta-1$ and $\zeta+1$. **ε** carries a small change of the field through both roots. Looping around +1 flips just the first root, multiplying their combined value by $-j$. Looping around both points multiplies it by $-1$. The ellipse can reveal a switch of foci, while distinguishing all four return factors takes the two lifted phases.

## Try it

Use Python 3.12 or later. The core has no third-party runtime dependencies. From a checkout run `python -m pip install -e .` in a virtual environment. [Setup for Windows, macOS and Linux](docs/getting-started.md).

Here is the first loop's endpoint check with rational arithmetic. The chosen root has all eight coefficients. Its square is unchanged after the loop.

```python
from ultracomplexmath import QONE, QI, QJ, QEPS

a, b = (3 + 4 * QI) / 5, (-3 + 4 * QI) / 10
root = a + QJ * b + QEPS * (a - QJ * b) / 2
after = -QJ * root
assert after != root and after**2 == root**2


def focus(z):
    A = (z + z.conjugate("j")) / 2
    B = (z - A) * QJ
    return B.abs2() / (A.abs2() + B.abs2())


assert focus(root) == (5 * QONE - 8 * QEPS) / 25
assert focus(after) == (20 * QONE + 8 * QEPS) / 25
```

The first coefficients are $1/5$ and $4/5$. The response to the same perturbation changes from $-8/25$ to $+8/25$. To see why the path selects this endpoint, [continue the root at 241 points](docs/focus.md) or run `python -m tools.loop_probe` from the checkout. Then reduce the observations to **two steps** in the lab. The observer can miss the switch.

## What is available

| I want to… | Start here |
| --- | --- |
| Calculate with numerical or exact coefficients | [First formulas](docs/getting-started.md) · [Rational arithmetic](docs/exact-arithmetic.md) |
| Understand where an operation is defined | [Three planes and two channels](docs/mathematics.md) · [API map](docs/api.md) |
| Follow a quantity through space and time | [Scalar fields](docs/fields.md) · [Maxwell fields](docs/maxwell.md) · [Projective paths](docs/unified-geometry.md#follow-a-path-through-a-pole) |
| Test a model against another calculation | [Experiments and reproduction commands](docs/gallery/README.md) · [Two sensitivities in one solve](docs/formula-compression.md) |

## Where next?

A field assigns an eight-component value to a space-time point. Which of those components can you recover from measurements, and which depend on your choice of representation? The [research programme](docs/research/README.md) separates established results, project derivations and open questions. The [cost comparison](docs/architecture/costs.md) tests what shorter formulas cost in actual computations.

[Documentation](docs/README.md) · [Changes in 0.7.0](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [History](docs/history.md) · [0BSD](LICENSE)
