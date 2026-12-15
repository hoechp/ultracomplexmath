# Bicomplex and dual bicomplex notation

[Original question](../history.md) · [Algebra](../mathematics.md) · [References](references.md)

Different names can describe the same multiplication table. In particular, the project uses j for a **split-complex** or **hyperbolic** unit. In many bicomplex presentations the second imaginary unit also has a name resembling j, but its square is negative. Check the squares before translating a formula.

## Generator dictionary

Use two commuting imaginary units $i_1=i$ and $i_2=ij$. Then $i_1^2=i_2^2=-1$ and $i_1i_2=-j$. This gives the inverse substitution $j=-i_1i_2$. With real coefficients the four-dimensional body is the bicomplex algebra. Adjoining a commuting square-zero ε gives its tangent algebra. A point of that algebra stores a bicomplex body and a bicomplex first variation. Over rational coefficients the same substitutions apply with rational components.

| Convention in the bicomplex basis | Project notation | Check |
| --- | --- | --- |
| First imaginary unit | `I` | `I**2 == -ONE` |
| Second imaginary unit | `I * J` | `(I * J)**2 == -ONE` |
| Hyperbolic product of the imaginary units | `-J` | Its square is 1 |
| First projector $(1+i_1 i_2)/2$ | `(ONE - J) / 2` | Selects the **minus** channel |
| Second projector $(1-i_1 i_2)/2$ | `(ONE + J) / 2` | Selects the **plus** channel |
| Negate both imaginary units | `x.conjugate("i")` | Conjugates each complex channel |
| Negate the second imaginary unit | `x.conjugate("j")` | Exchanges channels |
| Negate the first imaginary unit | `x.conjugate("i").conjugate("j")` | Exchanges and conjugates |
| Reverse the dual direction | `x.conjugate("eps")` | Negates the variation only |

The ordered pair returned by `channels()` starts at $j=+1$. Choose the other sign for $i_2$ and the two projector labels reverse. This matters when comparing phase windings or signed Stokes components.

```python
from ultracomplexmath import QI, QJ, QEPS, QONE, QZERO, ExactUltra

i1, i2 = QI, QI * QJ
assert i1**2 == i2**2 == -QONE and i1 * i2 == -QJ
e1, e2 = (QONE + i1 * i2) / 2, (QONE - i1 * i2) / 2
assert e1 * e2 == QZERO and e1 + e2 == QONE
x = ExactUltra(1, 2, 3, 4, 5, 6, 7, 8)
plus, minus = x.channels()
assert (e1 * x).channels()[1] == minus
assert (e2 * x).channels()[0] == plus
assert x.conjugate("j").channels() == (minus, plus)
assert x.conjugate("eps") == x.primal - QEPS * x.tangent
assert i2.conjugate("i").conjugate("j") == i2
```

## How to search for prior work

- **Bicomplex numbers and idempotents.** Mathieu, Marchildon and Rochon give the two-unit and idempotent descriptions in [section 2 of their paper](https://arxiv.org/pdf/1207.0766#page=3). That convention predates this project's [May 2017 Java snapshot](https://github.com/hoechp/ultracomplexmath/blob/954c19190ea862ee93e5e1a18295cc15f69649dd/README.md).
- **Dual numbers and tangent algebra.** The [Stacks Project description of tangent spaces](https://stacks.math.columbia.edu/tag/0B28) explains the geometric interpretation of a square-zero extension. It helps distinguish a variation of a field value from a change of position.
- **Dual bicomplex numbers.** Gül's [2020 article](https://nntdm.net/volume-26-2020/number-4/187-205/) uses the term in a study of sequences. See also the [2019 dual bicomplex construction](https://www.josa.ro/docs/josa_2019_2/a_11_Halici_387-398_12p.pdf#page=4). The dates identify particular references. They do not establish priority for the algebra or the code.
- **Split-complex and hyperbolic numbers.** [Dray and Manogue](https://books.physics.oregonstate.edu/GELG/csplit.html) discuss the split plane and boosts. When using such a result in the full algebra, specify which quadratic form and which conjugation it needs.

The [focus construction](../focus.md) combines a specific root path with an independently computed observation. The [operator example](observation.md) distinguishes first variations from mixed coefficients. Both can be tested independently of any naming or priority claim.
