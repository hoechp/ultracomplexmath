# Can you follow one focus all the way around?

[Documentation](README.md) · [Start the experiment](https://rawcdn.githack.com/hoechp/ultracomplexmath/acf18a75a7488e25097c81bfdcbb2d4382e55a75/docs/gallery/field-loops.html) · [Offline HTML](gallery/field-loops.html) · [Polar motion](polar-motion.md) · [Maxwell field](maxwell.md)

Choose **+1 only** and make a prediction before pressing **Play loop**. The first chart shows where you walk, in the coordinates of the algebraic input. The second shows what you could infer from a synthetic electric field. All units are normalized. The code below needs only the Python core.

Picture an electric vector tracing an ellipse over one optical period. Put a dot on one of the two foci. Move to a nearby point in space and put the dot on the nearer focus of the new ellipse. Repeat until you return to your original location.

**Which focus now has the dot?** The field at the starting point is unchanged. The dot has a history.

## 1 · Predict the exchange

Write the complex amplitudes of the two electric components as $u,v$. The real vector at phase $\theta$ is $\mathrm{Re}((u,v)e^{-i\theta})$. We will arrange $u=\zeta+pD$ and $v=i$. Here $p$ is a real parameter and $D$ is a fixed complex direction.

The circular combinations, with a common normalization removed, are $c_+=u+iv$ and $c_-=u-iv$. At $p=0$ these are $\zeta-1$ and $\zeta+1$. They are the two channels of $\zeta-j$. Choose square roots $r_+$ and $r_-$ and continue them along a path. Going once around just one of the two marked points changes exactly one sign.

The product $q=r_+\overline{r_-}$ changes sign when exactly one root does. To see why this matters, set $M=[\mathrm{Re}(u,v),\mathrm{Im}(u,v)]$ with those vectors as columns. It maps the unit circle onto the ellipse. The eigenvalues of $G=MM^\mathsf{T}$ are the squared semiaxes $a^2\ge b^2$. If the major axis makes an angle $\psi$ with the horizontal, then

$$
q^2=c_+\overline{c_-}
=G_{11}-G_{22}+2iG_{12}=(a^2-b^2)e^{2i\psi}.
$$

Thus $\pm q$ are the two foci. For circular polarization they coincide. The square-root ambiguity of the polarization axes is classical. See [Berry, Eqs. 1–5](https://michaelberryphysics.wordpress.com/wp-content/uploads/2013/07/berry368.pdf#page=1) and the [discussion of C-points and Stokes fields](https://www.frontiersin.org/journals/physics/articles/10.3389/fphy.2023.1147788/full).

## 2 · Check the arithmetic, including a small perturbation

Write $r_\pm=A\pm B$. Then $a=(|c_+|+|c_-|)/2=|A|^2+|B|^2$ and $\mathrm{Re}q=|A|^2-|B|^2$. The horizontal position measured from the right edge of the circumscribed circle, in units of its diameter, is

$$
P=\frac{a-\mathrm{Re}q}{2a}=\frac{|B|^2}{|A|^2+|B|^2}.
$$

This ratio depends on a chosen basis and on the chosen focus. It is not a fraction of transported energy.

```python
from ultracomplexmath import QONE, QI, QJ, QEPS, ExactStokes, ExactUltra

a0, b0 = (3 + 4 * QI) / 5, (-3 + 4 * QI) / 10
zeta, D = a0 * a0 + b0 * b0, a0 * a0 - b0 * b0
u, v = zeta + QEPS * D, QI
jones = ((QONE + QJ) * u + (QONE - QJ) * v) / 2
stokes = ExactStokes.from_jones(jones)


def check(w):
    assert w * w == u + QJ * QI * v
    r, l = (ExactUltra.from_channels(c, c) for c in w.channels())
    q = r * l.conjugate("i")
    a = (r.abs2() + l.abs2()) / 2
    assert q * q == stokes.s1 + QI * stokes.s2
    assert 2 * a * a == stokes.s0 + q.abs2()
    return q, (QONE - q.real_part() / a) / 2


w = a0 + QJ * b0 + QEPS * (a0 - QJ * b0) / 2
q, p = check(w)
assert q == 3 * QONE / 4 + 24 * QI / 25 + 5 * QEPS / 4
assert p == (5 * QONE - 8 * QEPS) / 25
assert check(-QJ * w) == (-q, (20 * QONE + 8 * QEPS) / 25)
assert check(-w) == check(w)
```

At the start $P=1/5$ and $\partial P/\partial p=-8/25$. After winding around $+1$ they become $4/5$ and $+8/25$. Simultaneously changing both signs is invisible to the focus. The full root can distinguish all four return factors. The focus distinguishes two classes.

## 3 · Get the ellipse from the electromagnetic field

Use seven plane waves in free space, each with angular frequency 5 and wavevector of length 5. The electric amplitude is perpendicular to its wavevector. For each wave [MaxwellMode.traveling](../src/ultracomplexmath/maxwell.py) supplies the corresponding magnetic amplitude. The field in the plane $z=0$ has electric phasor $(3(\sin 3x+i\sin 3y)+pD,i,0)$. Here we set $p=0$.

Construct the path by taking $A$ along a straight segment from $A_0$ to $-B_0$, $B=-1/(2A)$ and $\zeta=A^2+B^2$. It winds around $+1$ once and misses $-1$. The physical coordinates are $x=\arcsin(\mathrm{Re}\zeta/3)/3$ and $y=\arcsin(\mathrm{Im}\zeta/3)/3$. This selects one patch of a periodic field.

The next block uses only two real field samples per spatial point. The two samples are separated by a quarter period. The formula for the angle solves the real two-by-two ellipse problem. No channel phase routine is involved.

```python
from itertools import product
from math import asin, atan2, cos, hypot, pi, sin, sqrt
from ultracomplexmath import MaxwellField, MaxwellMode

wave = MaxwellMode.traveling
modes = [
    wave((3 * s, 0, 4 * t), (-0.75j * s, 0, 9j * t / 16)) for s, t in product((-1, 1), repeat=2)
]
modes += [wave((0, 3 * s, 4), (1.5 * s, 0, 0)) for s in (-1, 1)]
field = MaxwellField(modes + [wave((0, 0, 5), (0, 1j, 0))])


def mark(s, previous):
    A = (1 - s) * (3 + 4j) / 5 - s * (-3 + 4j) / 10
    B = -1 / (2 * A)
    zeta = A * A + B * B
    x, y = asin(zeta.real / 3) / 3, asin(zeta.imag / 3) / 3
    e, f = [[v.real for v in field.at(x, y, 0, time=t).electric] for t in (0, pi / 10)]
    xx, yy = e[0] ** 2 + f[0] ** 2, e[1] ** 2 + f[1] ** 2
    xy = e[0] * e[1] + f[0] * f[1]
    gap = hypot(xx - yy, 2 * xy)
    if gap <= 1e-12 * (xx + yy):
        raise ValueError("Unresolved foci in this display")
    phi = atan2(2 * xy, xx - yy) / 2
    q = sqrt(gap) * complex(cos(phi), sin(phi))
    if (q * previous.conjugate()).real < 0:
        q = -q
    a = sqrt((xx + yy + gap) / 2)
    return q, (1 - q.real / a) / 2


def follow(n):
    q = 1 + 0j  # Choose the initial focus on the right.
    for index in range(n + 1):
        q, P = mark(index / n, q)
    return P


assert abs(follow(240) - 0.8) < 1e-12
assert abs(follow(2) - 0.2) < 1e-12
```

**Try to break the rule.** With only two steps the nearer focus makes the wrong choice. Even agreement at the endpoints can hide an intermediate switch. A sampling guarantee needs information between the samples. In this experiment the four prescribed paths have an analytic derivative bound and 960 rationally verified interval inequalities. A freely drawn path needs its own checks.

**What is shared?** The packed Maxwell field uses $E+ijB$ in each spatial component. The Jones input uses the two channels for linear amplitudes $u,v$. The root calculation uses $u\pm iv$. The changes of basis are deliberate. Applying a Jones interpretation directly to the electric–magnetic packing would change the experiment.

**What is local?** At a single location the ellipse determines an unordered pair. Following the dot requires memory and adequate spatial sampling. A physical measurement also needs a time reference or equivalent polarization data, sufficient resolution and an uncertainty model. The seven-wave construction is an analytic example, without a claim of new physics.

## 4 · Can we see the switch without a clock?

In the same observation plane, suppose we know the cycle mean of the squared projection of the real electric field in each of three linear directions. This is a model of local field readout. It does not assert that a particular detector measures a local Poynting flux or samples the seven beams independently. Let $n_\theta=(\cos\theta,\sin\theta)^\mathsf{T}$. The ideal value is $I_\theta=n_\theta^\mathsf{T}G n_\theta/2$. Only the projected ellipse is needed. The sign of circular polarization and the absolute optical phase are absent.

Write $L=S_1+i S_2$. With angles in degrees, the [usual linear Stokes contrasts](https://www.gb.nrao.edu/sdss07/Pages/talks/Polarization%20-%20CHeiles.pdf#page=7) in our peak-amplitude convention are

$$
S_0=2(I_0+I_{90}),\qquad S_1=2(I_0-I_{90}),\qquad
S_2=4I_{45}-2(I_0+I_{90}).
$$

The factor two accounts for the time average of a squared sinusoid. Since $L=q^2$, keeping track of half the continuously unwrapped argument of $L$ tells us which direction the marked focus points. Equivalently, of the two opposite directions choose the one making an acute angle with the previous choice. The squared distances to the previous focus differ by four times a dot product, so the two criteria agree even if the radius changes. A right angle is a tie. A circular state has $L=0$ and has no separate foci.

**Why include the diagonal reading?** Open [the two-polarizer comparison](gallery/field-loops.html#measurement) and sweep the angle before adding the third direction. Consider two paths of local ellipses independent of the prescribed Maxwell construction, each with $S_0=2$. Take $L_A=e^{it}$ and $L_B=\cos t+i$, for $0\le t\le 2\pi$. Both are attainable. In each case the symmetric matrix

```math
G=\frac{1}{2}\begin{pmatrix}2+S_1&S_2\\S_2&2-S_1\end{pmatrix}
```

is positive definite since $|L|<2$. Its positive square root can serve as the real matrix $M$. The readings $I_0=(2+\cos t)/4$ and $I_{90}=(2-\cos t)/4$ coincide for the entire two paths. $L_A$ has winding one. $L_B$ retraces a segment above zero. Only the first path swaps the foci. This is a limitation of that orthogonal pair over the general class. It does not establish a lower bound for every instrument or a known parametric field.

**How many digits do you need?** Add 45° and set the path angle to 87°. The diagonal readings are $(2+\sin t)/4$ and $3/4$. The difference $(1-\sin t)/4$ is about 0.000343. Both displays would show 0.750 at three decimal places. At four they show 0.7497 and 0.7500. Repeat at 90° and 93°. Of the 121 positions on this slider, only 90° gives equality in the model. Display rounding hides the other two differences at three places. Resolving the digits on screen says nothing about the precision of a physical instrument.

### Why 240 steps suffice

The [path model](../examples/loop_model.py) uses the same $A_0,B_0$ for all four paths. At each step set $B=-1/(2A)$, $\zeta=A^2+B^2$ and $Z=A+jB$. The identity $2AB=-1$ gives $Z^2=\zeta-j$. Since $D$ is fixed, the full root is $W=Z+\varepsilon D/(2Z)$. The real parameter $p$ shifts $\zeta$ by $pD$. Neither $D$ nor its derivative denotes a velocity along the path.

| Loop | Path of A | Windings of the two channels | End factor | P and its derivative at p = 0 |
| --- | --- | --- | --- | --- |
| Right | Segment to −B₀ | (1, 0) | −j | 4/5, +8/25 |
| Left | Segment to B₀ | (0, −1) | j | 4/5, +8/25 |
| Both | Positive semicircle about 0 | (1, 1) | −1 | 1/5, −8/25 |
| Neither | Positive circle of radius 1/5 about A₀ − 1/5 | (0, 0) | 1 | 1/5, −8/25 |

At the beginning $A_k$ of an interval of length $1/240$, the bound on $|A-A_k|$ is $r=2/240$ for either line and the small circle, or $4/240$ for the semicircle. The circular arcs use the rational quarter turn $(1+it)/(1-it)$ for $0\le t\le1$, with speed at most 2 before scaling.

Since $2r<|A_k|$, each root $A\pm B$ changes by at most $h=r(1+1/|A_k|^2)$. The [exact interval checks](../tools/loop_probe.py) verify for all 960 intervals that

$$
100h^2 < \min_{\pm}|A_k\pm B_k|^2,\qquad
\min_{\pm}|A_k\pm B_k|^2>1/8.
$$

Each root stays inside a disk of radius less than one tenth its initial magnitude. The argument changes by less than $\arcsin(1/10)$. The two changes add in the worst case for the focus. In each squared channel the relative displacement is below 0.21. Thus for $|p|\le 1/16$, the shift $|pD|<5/64$ cannot introduce a channel zero, since $0.79/8>5/64$. The sampling and readout bounds below use $p=0$.

Run `python -m tools.loop_probe` in a checkout to compare all 964 samples with the [independent readout](../examples/focus_readout.py), using the [scalar wave](#move-the-zeros) for the numerical continuation.

### A bound for the four prescribed paths

At each sample let the readout be $Y_\theta=g(I_\theta+e_\theta)+b$ for a common gain $g>0$ and background $b$. Both may vary between samples. Assume $|e_\theta|\le\delta=1/64$ in the input units of this example. This is an absolute bound, not a percentage or an empirical noise estimate. Use all three readings at each position. The background cancels from the two contrasts and the common positive gain drops out of their argument. A different offset or gain at each angle needs its own calibration.

1. The error in $L$ after division by $g$ has components $2(e_0-e_{90})$ and $4e_{45}-2(e_0+e_{90})$. Its norm is at most $8\delta=1/8$. The norm of this linear map is convex on the error cube, so checking the eight vertices suffices. At equal first two signs the values are 0 or $8\delta$. At opposite signs the norm is $4\sqrt{2}\delta$.
2. At $p=0$, all 964 samples satisfy $|L|^2>1/16$ in exact rational arithmetic. The smallest sampled magnitude is about 0.25821, on the left path at step 137. A disk of radius $1/8$ about any of these values has angular half-width less than $\arcsin(1/2)=30^\circ$. The corresponding axis error is less than $15^\circ$.
3. On every interval the noiseless change in the focus direction is bounded by $2\arcsin(1/10)$ from the two root disks in the [sampling argument](#why-240-steps-suffice). Including both endpoint errors, the angle between the two correct measured directions is less than $42^\circ$. The starting angle of $3/4+24i/25$ is less than $60^\circ$, so the initial right-hand choice and the final side are unambiguous. Induction proves that the nearest-direction rule follows the correct sign throughout, even for errors that vary adversarially within the bounds.

[The optical probe](../tools/loop_probe.py) checks all 960 edges and all 64 pairs of consecutive vertices per edge. Each possible current vertex must give the same oriented axis for all eight previous vertices. All 61,440 comparisons passed. The argument for the interior of each error cube uses the angular bound above. The vertex sweep alone would not prove it. Its numerical results include one minimum per path. The earlier noiseless two-time measurements and the present three projected intensities are independent readout choices for the same ideal field.

### The percentage has a stronger calibration requirement

In the absence of error, a common gain alone changes the length scale of both the focus and the semiaxis by the same factor. A common unknown baseline can change their ratio. Here is an exact ambiguity for a local ellipse with no further prior.

At the start the semimajor axis is $5/4$ and $\mathrm{Re}q=3/4$. The normalized position is $1/5$. Add $11/16$ times the identity to $G$. Both squared semiaxes increase by $11/16$ and $q^2$ stays fixed. The new semimajor axis is $3/2$, giving position $1/4$. At unit gain every ideal squared projection increases by $11/32$. The original ellipse with background $11/32$ and the new ellipse with background zero produce identical readings in **every** direction. This is a pointwise ambiguity for unrestricted ellipses. Prior knowledge of the seven-wave field, a calibrated reference, or a separately determined background can remove it.

The robust claim concerns **which side the mark ends on** on the given paths. Exact recovery of 20% and 80% needs the additional information. The bounds do not cover a displaced observation plane, inaccurate angles, unequal responses, spatial averaging, model mismatch, temporal incoherence or unsampled windings on a different path.


## Move the zeros

A separate scalar example in [the same lab](gallery/field-loops.html#wave) uses a unit-speed periodic wave on real space and time. Set $\zeta=3(\sin x+i\sin y)$ and

$$
F_p=e^{-it}\left[\zeta+(p+\varepsilon)D e^{iz}-j e^{i(2jz-t)}\right].
$$

The first two groups have frequency and wave number 1. The last has frequency 2 and wave number 2 in each channel. Differentiating twice therefore gives $F_{tt}=\Delta F$ for the body and its variation. At $z=t=p=0$ the same eight-coordinate input reappears. This scalar field and the seven vector waves use different spatial charts.

At $p=0$ keep the circle $|\zeta-1|=1$ fixed. The zeros are $C_+=e^{i(2z-t)}$ and $C_-=-e^{i(-2z-t)}$. The winding of each channel is one exactly when the corresponding zero lies inside this circle. If a zero lies on the boundary, regular continuation breaks down. Try $(z,t)=(0,0),(\pi/2,0),(\pi/4,\pi/2),(\pi/4,0)$ and then $(0,\pi/3)$. For freehand paths, check whole segments including the closing edge.

[Change the channel view](gallery/field-loops.html#wave) to compare the two separate wave values and their reconstruction. The [coupling experiment](research/observation.md) adds an explicit swap to a separate generator.

The roots keep four signs in combination. The labelled focus retains one bit. A single unlabelled ellipse retains neither. Compare [what survives a polarization measurement](five-experiments.md) or [follow both phases](polar-motion.md).
