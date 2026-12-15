# Can a third reading expose a bad fit?

[Try the controls](https://rawcdn.githack.com/hoechp/ultracomplexmath/acf18a75a7488e25097c81bfdcbb2d4382e55a75/docs/gallery/impact-lab.html#holdout) · [Offline file](impact-lab.html#holdout) · [Optical model](impact.md#1-antireflection-coatings-with-manufacturing-tolerances) · [Research questions](../research/roadmap.md)

Two different mechanisms can explain a change in reflected light. A coating may be thicker than expected, or a detector may have an offset. Two readings can determine those two parameters locally. **What if a third parameter also changed?** Choose another reading before looking at the data. Use it to test the prediction.

All numbers below describe a synthetic, lossless stack. The first two indices are 1.22 and 1.38, followed by glass of index 1.52. Incidence is from air. Each nominal thickness is $550/(4n)$ nm. Indices are constant, wavelengths are in vacuum and the two thickness scales $a,c$ are dimensionless. The design grid has 13 wavelengths from 400 to 700 nm by 25, five angles from 0° to 60° by 15 and both tangential polarizations. No device measurements enter this example.

## Fit two readings

Use $y_i=R_i(a,c)+b+\eta_i$ with a common additive background $b$. Each error is independent Gaussian noise with standard deviation $\sigma=0.0002$ in absolute reflectance units. Fix $c=1$ during fitting. Subtract the readings to remove the background. At nominal thickness let $A_i=\partial_a R_i$ and $C_i=\partial_c R_i$. Maximizing $|A_1-A_2|$ gives the most precise local estimate of $a$ under these assumptions. Take 400 nm at 0° and 700 nm at 60°, both s. At normal incidence the two polarizations tie.

The [design code](../../examples/measurement_plan.py) evaluates two independent first variations by running the [scattering equations](../../examples/scattering.py) twice. [Synthetic readings](../../examples/measurement_data.py) come from an ordinary complex reflection recursion. The fit uses the two characteristic matrices, solves for the contrast by bisection on the chosen branch and recovers $b$ from the mean offset. The nominal local uncertainty $\sqrt{2}\sigma/|A_1-A_2|$ is about 0.00324 in first-layer scale.

```python
from examples.measurement_plan import design

plan = design()
assert plan.fit == ((400, 0, "s"), (700, 60, "s"))
assert len(plan.checks) == 128
best = plan.checks[0]
assert best.setting == (500, 60, "s")
assert 3.11 < best.score < 3.12
```

## Keep the third reading out of the fit

Changing the second thickness also changes the first two readings. Some of its effect disappears when the first scale and background are refitted. The predicted third reading responds to errors in the first two with weights $t,1-t$. Subtract that response from the third reading's sensitivity.

$$
t=\frac{A_3-A_2}{A_1-A_2},\qquad H=C_3-t C_1-(1-t)C_2,\qquad
s_3=\sigma\sqrt{1+t^2+(1-t)^2}.
$$

Rank unused readings by $0.01|H|/s_3$. The highest local score is 3.119 for 500 nm, 60°, s. At 525 nm, 60°, s the score is 3.093. The margin is small. A different noise model, prior uncertainty or cost could change the ordering.

Simulate 10,000 fresh sets of four readings at each true thickness, with $a=1$, $b=0.001$ and seeds 63124 and 63125. The two candidate checks see the same fit and independent readout noise. Flag a mismatch when the absolute residual exceeds $2s_3$.

| Third reading | Local score | False alarms at c = 1 | Flags at c = 1.01 | Noiseless residual at c = 1.01 in units of $s_3$ |
| --- | ---: | ---: | ---: | ---: |
| 550 nm, 0°, s | 0.113 | 431 | 482 | 0.074 |
| 500 nm, 60°, s | 3.119 | 458 | 8,594 | 3.083 |

When $c=1.01$ the noise-free fit gives $a$ near 0.998775 and $b$ near 0.0009792. Both fitting points agree exactly to working precision. A large third residual indicates a mismatch with the model. Wavelength error, dispersion or a changing offset could also cause it.

## Local recovery has a second solution elsewhere

Fit within the manufacturing band $0.9\le a\le1.1$. A contrast outside the endpoint range raises `ValueError`. A separate small bracket from 5.3753 to 5.3754 also contains a solution to the same two-reading problem when $a=1.05$ and $b=0.001$. The code accepts either ordering of the contrast endpoints. A bracket alone cannot certify global uniqueness.

| First scale | Background | 400 nm, 0° | 700 nm, 60° | 550 nm, 0° |
| ---: | ---: | ---: | ---: | ---: |
| 1.05 | 0.001 | 0.00451347 | 0.03755331 | 0.00841287 |
| 5.3753739194 | 0.0020013766 | 0.00451347 | 0.03755331 | 0.01100193 |

The two candidates differ by about 12.95 single-reading noise levels at 550 nm. This separation concerns these two fixed candidates. It gives no global false-positive rate.

## When a transfer matrix loses its determinant

An individual lossless layer has unit determinant. A long product can have huge entries whose differences no longer resolve that determinant. Even a plausible reflected amplitude can accompany a badly conditioned matrix.

Use `coating_scattering` for a long stack. A two-port scattering matrix relates incoming and outgoing waves. For adjacent sections A and B eliminate their two shared waves using the denominator $1-r'_A r_B$. Here primes label right incidence. For example $t=t_B t_A/(1-r'_A r_B)$. Propagate the thickness variation through the same products and division. The two polarizations are evaluated separately.

In a lossless stack, evaluate both amplitudes directly. Use the darker port to obtain its own power and derivative, then conservation for the brighter port. For a very reflective stack the resolved measurement is $T=(q_{\mathrm{out}}/q_{\mathrm{in}})|t|^2$. Computing $1-R$ from an already rounded $R$ could return zero. The [tests](../../tests/test_scattering.py) separately check the raw amplitudes in both directions, reciprocity and interference at the input ports.

```python
from examples.scattering import coating_scattering

pair = tuple((n, 550 / (4 * n)) for n in (1.45, 3.4))
coating = coating_scattering(530, layers=pair * 25)
assert coating.reflectance.real == 1
assert 2.84e-18 < coating.transmittance.real < 2.85e-18
assert -1.05e-18 < coating.transmittance.eps < -1.03e-18
```

The [90-digit probe](../../tools/scattering_probe.py) multiplies the full transfer matrices and independently differentiates the first one. It checks every count from 10 to 30 pairs at 500, 530 and 550 nm, at 0° and 35° for each polarization. On this grid of 252 cases, error in transmitted power divided by its reference value was below $10^{-13}$. The derivative error is normalized by power as well, so the scale stays meaningful at a stationary point. These are bounded tests. Strong resonances, underflow, absorption and evanescent waves require separate treatment.

## Reproduce

From the checkout run `python -m examples.measurement_plan` for the design and `python -m examples.measurement_data` with the arrays extra for the alias and simulations. Run `python -m tools.scattering_probe` with mpmath installed separately for the 90-digit comparison. The [design tests](../../tests/test_measurement_plan.py) compare the two first variations with differences of independently calculated observations.
