# Does observing two channels mean they interact?

[Research](README.md) · [Try the switch](https://rawcdn.githack.com/hoechp/ultracomplexmath/acf18a75a7488e25097c81bfdcbb2d4382e55a75/docs/gallery/field-loops.html#wave) · [Derivation of the marked focus](../focus.md)

A map can combine the two channels at readout even when the evolution leaves them independent. To test for transfer, prepare one empty channel, evolve and inspect it **before** projecting to a single observation.

## What each experiment retains

| Experiment | Independent variables | State and evolution | Observation | Information lost |
| --- | --- | --- | --- | --- |
| [Marked focus](../focus.md) | Path position, field perturbation and optical phase | Two circular amplitudes and their lifted square roots. Seven transverse waves realize the electric field on one plane. | Real vectors a quarter period apart, or three linear intensity readings | One focus cannot distinguish a simultaneous change of both root signs. A single ellipse has no label. |
| [Polar motion](../polar-motion.md) | Two lifted angles | Two independent square roots | Return factor from winding parity | Parity forgets the number of complete double turns. |
| [Coupled modes](../gallery/README.md#coupled-motion-and-sensitivity) | Time and coupling | The coefficients of 1 and j exchange amplitude. Their sum and difference evolve independently. | Two intensities and their rate derivatives | Intensities lose phase. A change of basis changes which two quantities appear to mix. |
| [Projective path](../unified-geometry.md#follow-a-path-through-a-pole) | Real path parameter | Two homogeneous pairs with chart changes | Local ratios and slopes | A ratio removes common unit scaling. A single chart may fail at a pole. |
| [Four bars](../four-bar.md) | Crank position and branch | Exact bar constraints at successive poses | Positions, velocities and compatibility with accelerations | A velocity alone can pass a linear test at a toggle while failing the next one. |
| [Five experiments](../five-experiments.md) | Sheet, slice, ruling, retardance or frequency | Rational roots, Cauchy polynomials, Segre pairs, coherency and filter modes | Representatives, traces, coordinates, Stokes parameters and power | For example, a global phase drops out of the coherency matrix. Power loses filter phase. |
| [Maxwell field](../maxwell.md) | Three coordinates and time | Real electric and magnetic vectors with transverse Fourier data | Energy, flux or a moving observer's field | A scalar energy density cannot recover the two vectors. A real field requires conjugate Fourier partners. |
| [Engineering lab](../gallery/impact.md) | Optical scale, frequency or damping | Ordered layers, node equations or a two-mode generator | Power, impedance or displacement | Optical power drops phase. A restricted frequency band can hide sensitivity to one resistance. |

## Multiply, then mix

Use the ordered split channels $x_+,x_-$. Multiplication by a scalar with channels $a_+,a_-$ gives $(a_+x_+,a_-x_-)$. An empty minus channel stays empty. This also applies to the [two scalar waves](../focus.md#move-the-zeros) in the guide. The operation $S(x)=\overline{x}^{\,j}$ exchanges the channels and satisfies $S^2=1$. The generator $i\kappa S$ gives a different prediction.

```math
e^{i\kappa\tau S}
\binom{1}{0}
=\binom{\cos(\kappa\tau)}{i\sin(\kappa\tau)}.
```

At $\kappa=1$ the minus intensity is $\sin^2\tau$ and its rate derivative is $\tau\sin(2\tau)$. In the [wave controls](../gallery/field-loops.html#mixing), compare the two evolutions at $\tau=\pi/4$. The seed controls which derivative is stored. The state at the base rate remains the same.

```python
import math
from ultracomplexmath import ONE, ZERO, I, J, EPS, ModeOperator

entry = (ONE + J) / 2
tau = math.pi / 4
rate = I * (ONE + EPS)
solo = ModeOperator(rate, ZERO).flow(tau)(entry)
coupled = ModeOperator(ZERO, rate).flow(tau)(entry)
assert solo.channels()[1] == (0j, 0j)
power, change = coupled.abs2().channels()[1]
assert abs(power - 0.5) < 1e-14 and abs(change - tau) < 1e-14
unseeded = ModeOperator(ZERO, I).flow(tau)(entry)
assert coupled.primal.isclose(unseeded) and unseeded.tangent == ZERO
```

For the real Maxwell field, the combinations $E+iB$ and $E-iB$ at a real event are conjugates. Setting just one to zero there would force both to vanish. The two-mode preparation above concerns a general pair of complex amplitudes. Applying it to a physical field requires a specified basis, evolution and reality conditions.

## Two first variations or one mixed derivative?

For $f(u,v)=uv$ at the origin the value and both first derivatives vanish. Its mixed derivative is 1. Sending the two inputs to any multiples of the same ε loses that term, including when those multiples are different projectors. For this example use a second square-zero direction $N$ represented by an upper triangular matrix. The top right entry of the product retains the mixed coefficient.

```python
from ultracomplexmath import ModeOperator, QEPS, QONE, QZERO

p = QEPS * QONE
assert p * p == QZERO
inner = ModeOperator(p, QZERO)
outer = ModeOperator.from_matrix(QZERO, QONE, QZERO, QZERO)
assert (outer @ outer).matrix() == ((QZERO, QZERO), (QZERO, QZERO))
assert outer @ inner == inner @ outer
assert (outer @ inner).matrix()[0][1].eps == 1
```

Here $N$ is an operator and ε differentiates its coefficient. To model two independent variable directions without dedicating a physical operator to one of them, a separate outer tangent type would be needed. This example has no general Hessian interface. For numerical mixed steps, specify the analytic extension and report the [step-size error curve](experiments.md#mixed-higher-derivatives). The [tests of real-linear derivatives](../../tests/test_real_observations.py) show that conjugation and intensity preserve real combinations of directions while multiplication by i can change the derivative law. Separate cosine and sine variations probe independent quadratures of a real vacuum field.

[Executable tests](../../tests/test_loop_experiment.py) · [Two independent first variations](../formula-compression.md) · [Next questions](roadmap.md)
