# One window determines the rank of every graded block

[Research](README.md) · [Window calculation](higher-power-rank.md) · [Implementation](../../examples/central_rank.py) · [Independent check](../../tools/central_rank_probe.py)

**Research note for review.** This proposed deduction combines a two-variable Hilbert function argument with the existing moment calculation. It has not been independently refereed. Publication priority and the interpretation as a classification in Problem 4.19 remain open. The functions below are checkout examples.

The practical point is that one can predict the rank at any index and the combined loss without listing every degree.

```python
from examples.central_rank import rank_profile, jordan_count

profile = rank_profile(4, 8, 3, 2)
assert list(profile.indices) == [7, 8, 9, 10, 11]
assert [profile.at(k) for k in profile.indices] == [1, 2, 2, 2, 1]
assert list(profile.deficient) == [9]
assert profile.total == 8 and profile.loss == 1
assert sum(s * jordan_count(4, 8, 3, s) for s in range(1, 5)) == 32
```

## 1. Statement

Let $1\le m\le n$, $d\ge 0$, $\ell\ge 1$ be integers. In $R=F[x,y]/(x^m,y^n)$ set

$$
f=h_d^\ell,\qquad h_d=\sum_{i=0}^d x^iy^{d-i},
\qquad L=d\ell,\qquad T=m+n-L.
$$

The indexing agrees with [Noferini, Definition 4.10 and Problem 4.19](https://arxiv.org/html/2512.08399v5#S4.SS3) for $d>0$. For $d=0$ the map is the identity. If $T<2$, multiplication by $f$ is zero and there are no admissible blocks. Otherwise put

$$
a=\min(m,\lfloor T/2\rfloor),\qquad b=\min(m,T-a),\qquad
\gamma_i=[z^i]\,(1+z+\cdots+z^d)^\ell.
$$

Take missing coefficients to be zero. Compute just one rank over $F$,

$$
\rho=\mathrm{rank}\left(\gamma_{m-b+j-i}\right)_{0\le i\lt a,\ 0\le j\lt b}.
$$

**Claim.** For $L+1\le k\le m+n-1$, the rank of the block $R_k$ and the rank of the full operator are

$$
\boxed{\mathrm{rank}R_k=\min(\rho,k-L,m+n-k)},\qquad
\boxed{\mathrm{rank}(\times f)=\rho(T-\rho)}.
$$

The block capacity is $\min(m,k-L,m+n-k)$. Hence **some block is deficient exactly when $\rho<a$**. In that case the deficient indices are precisely the integers from $L+\rho+1$ to $m+n-\rho-1$, inclusive. Subtract the block rank from its capacity for the individual losses. The total loss is

$$
\Delta=a(T-a)-\rho(T-\rho)=(a-\rho)(T-a-\rho).
$$

Write $e=a-\rho$. For these powers of $h_d$, this is always $e(e+(T\bmod 2))$. Indeed, if $T\ge 2m$, then $a=b=m$ and the chosen block is triangular with diagonal $\gamma_0=1$, so $e=0$. Otherwise $T-2a=T\bmod 2$. The square or consecutive-product pattern therefore extends to arbitrary positive powers. The value of $e$ depends on the weighted coefficients. Replacing $d$ by $d\ell$ in a first-power rule would lose that information.

## 2. Why a single window suffices

### The index shift

Write $R_j$ for a graded piece of the ring when it is the source or target of a multiplication map. In expressions involving block ranks, $R_k$ denotes the matrix in the cited definition. Power zero enters only when counting Jordan blocks, where the operator is the identity.

Write $N=T-2$ and let $M_s:R_s\to R_{s+L}$ multiply by $f$ for $0\le s\le N$. Put $s=k-L-1$. Order the monomials of degree $s$ by increasing exponent of $x$. Their first such exponent is $\max(0,s-n+1)$. The corresponding first exponent in degree $s+L$ is $\max(0,s+L-n+1)$. The difference is $\min(L,\max(0,k-n))$. Consequently $M_s^{\mathsf T}$ has exactly the entries of $R_k$ in Definition 4.10. The dimensions are $u(k-L)$ and $u(k)$ for $u(t)=\min(t,m,n,m+n-t)$. Their smaller value reduces to the stated capacity. At $s=\lfloor N/2\rfloor$ we have $k=L+\lfloor T/2\rfloor$. The shape is $a$ by $b$ with offset $m-b$, including the case $T\ge 2m$.

### Symmetry

Set $H_s=\mathrm{rank}M_s$. Multiplication followed by extraction of the coefficient of $x^{m-1}y^{n-1}$ pairs $R_j$ perfectly with $R_{m+n-2-j}$. Each monomial has exactly one complementary monomial. The identity $(fu)v=u(fv)$ makes $M_s$ and $M_{N-s}$ adjoint under these pairings. Therefore $H_s=H_{N-s}$.

### Why there can be no second rise

In the polynomial ring $S=F[x,y]$ let $J=((x^m,y^n):f)$. Then $H_s=\dim S_s-\dim J_s=s+1-\dim J_s$. If $J_s\ne 0$, then

$$
\dim J_{s+1}\ \ge\ \dim(xJ_s+yJ_s)\ \ge\ \dim J_s+1.
$$

For the second inequality choose a basis with distinct leading exponents of $x$ in a fixed monomial order. Products by $y$ give the same leading exponents. Multiplying the basis vector with largest such exponent by $x$ gives one more. This argument takes place in $S$, before truncation.

Once $H_s<s+1$, it follows that $H_{s+1}\le H_s$ in every subsequent degree. If $f=0$ in $R$ all ranks vanish. Otherwise let $j$ be the first degree with $J_j\ne 0$. Before $j$ the ranks are $1,2,\ldots,j$. If $j$ lies at or before the middle, symmetry gives $H_{N-j+1}=H_{j-1}=j$. Nonincrease after the first relation forces the whole intervening segment to equal $j$. If there is no such relation through the middle, reflection already determines the rest. In either case

$$
H_s=\min(s+1,N-s+1,\rho).
$$

This last profile argument works for any homogeneous $f$ of the indicated degree, even over a finite field. For a general $f$ one uses its own coefficients in the window and keeps the unsimplified loss formula. The two-variable Hilbert function constraint is classical. See [Iarrobino, Lemma 2.3](https://arxiv.org/pdf/math/0407364#page=4). The explicit proof above makes the dependence on two variables and on the perfect pairing visible.

### Summation

The images of the maps $M_s$ lie in different homogeneous degrees. For $r\le\lfloor T/2\rfloor$,

$$
\sum_{t=1}^{T-1}\min(t,T-t,r)
=\sum_{j=1}^{r}(T-2j+1)=r(T-r).
$$

Apply this first with $r=\rho$ and then with $r=a$ to obtain the total rank and capacity.

## 3. A parameter test in characteristic zero

A single central rank is still a potentially large rank. The [existing moment reduction](higher-power-rank.md#from-the-missing-coefficients-to-moments) removes that obstacle. For completeness, here is the specialization. It uses no large Toeplitz matrix.

Let $D=d+1$ and define the two integer tails

$$
E=[0,m-a)\ \cup\ [m,b+L),\qquad E_t=\{j\in E:j\equiv t\pmod D\},
\qquad m_t=|E_t|.
$$

If the $b$ entries of an input vector are the coefficients of a polynomial in reverse order, the central window requires the coefficients in $[m-a,m)$ of its product with $K^\ell$ to vanish, where $K=1+\cdots+z^d$. Thus the kernel is identified with polynomials $W$ supported on $E$ that are divisible by $K^\ell$. The quotient automatically has degree below $b$.

In characteristic zero the nontrivial roots of unity of order dividing $D$ are simple roots of $K$. Divisibility is equivalent to $K$ dividing $(z\,d/dz)^i W$ for $0\le i<\ell$. Modulo $z^D-1$, a polynomial of degree below $D$ divisible by $K$ is a scalar multiple of $K$. The vectors of moments of orders $0,\ldots,\ell-1$ of the tail weights must therefore agree in all residue classes. Each class contributes a local kernel of dimension $(m_t-\ell)_+$ by the Vandermonde determinant. The common vector must belong to every class image.

Make a matrix $C$ of width $\ell$. For each class with $m_t<\ell$, include the coefficient vectors, in increasing powers of $X$, of

$$
X^u\prod_{j\in E_t}(X-j),\qquad 0\le u<\ell-m_t.
$$

These polynomials span the annihilator of that local image. Thus the dimension of their common kernel is $\ell-\mathrm{rank}C$. Adding the local kernel dimensions and subtracting the unavoidable rectangular nullity gives

$$
e=\sum_{t=0}^{D-1}(m_t-\ell)_+
  +\ell-\mathrm{rank}C-(b-a).
$$

**Decision rule.** A positive $e$ detects rank loss. Set $\rho=a-e$ and use the formulas in Section 1. This is a finite arithmetic criterion in $(m,n,d,\ell)$ with an auxiliary rank of width $\ell$. A residue-only closed form for every $\ell$ remains open.

**Compression.** Cut the residue range $[0,D)$ at the residues of $m-a,m,b+L$. The counts of terms below an endpoint $u$ equal $\lceil (u-t)/D\rceil$ and are constant on each of at most four resulting intervals. Weight each excess by the interval length. On an interval of width $w$ with $m_t=j<\ell$, all nodes translate together. The row coefficients are polynomials of degree at most $j$ in that translation. The first $\min(w,j+1)$ residues span the same row space by interpolation. At most $4\ell^2$ rows are required. At fixed $\ell$ this bounds the number of arithmetic operations independently of $m,n,d$. Bit sizes depend on the input. Producing a literal list of all ranks still requires time proportional to the list length.

The window implementation computes $\rho$ by applying [moment_band_rank](../../examples/moment_ranks.py) with arguments $(a,b,d,\ell,m-b)$. This specialization concerns characteristic zero. In positive characteristic the profile remains valid for the actual central rank over that field. For $(3,3,1,2)$ the middle determinant is 3, giving a concrete distinction.

## 4. A closed subfamily for all powers

Assume characteristic zero, $D=d+1\ge m$ and $T\ge2$. Then the calculation of the middle rank requires no elimination.

$$
\boxed{\rho=\min\{a,\max(\ell,n-L)\}.}
$$

Consequently **there is a deficient block exactly when**

$$
2\ell+2\le T\le 2m-2.
$$

This extends the annihilator idea in [Noferini, Proposition 4.16 and Example 4.17](https://arxiv.org/html/2512.08399v5#S4.SS3) to a necessary and sufficient test in this parameter range.

### Upper bound

Put $q=\max(\ell,n-L)$ and $g=y^{q-\ell}(y-x)^\ell$. Since $x^D=0$ in $R$,

$$
g f=y^{q-\ell}(y^D-x^D)^\ell=y^{q+L}=0\quad\text{in }R.
$$

Thus $g$ is a nonzero polynomial in $J_q$ before truncation. If $q<a$, the first-relation argument gives $\rho\le q$. Otherwise the capacity bound $\rho\le a$ suffices.

### Lower bound

Let $U$ be the $m$ by $m$ matrix with ones on and above the diagonal and zeros elsewhere. In the middle window only coefficient indices below $m$ occur. Modulo $z^m$ we have

$$
(1+z+\cdots+z^d)^\ell=(1-z)^{-\ell}.
$$

Thus the middle window consists of the first $a$ rows and last $b$ columns of $U^\ell$. Write $c=m-b$. When $n-L>\ell$, we have $a-c=\min(m,n-L)>0$. Rows $c,\ldots,a-1$ and the first $a-c$ window columns give an upper triangular minor with diagonal one. Its size is the desired bound.

For $n-L\le\ell$, set $r=\min(a,\ell)$. Consider rows $0,\ldots,r-1$ and columns $c,\ldots,c+r-1$ of $U^\ell$ in the full matrix. Every minor of $U$ is zero or one. Indeed, each column of the selected square consists of an initial string of ones. Nonsingularity forces these lengths to be $1,\ldots,r$ in order. Cauchy–Binet expresses the desired minor of $U^\ell$ as a sum of nonnegative integers. At least one term is one. Start from the row index set, add $c$ to its last entry, then to the second last and so on. Each of these $r$ moves gives a minor of $U$ equal to one. Use stationary moves for the remaining factors. This proves $\rho\ge r$.

Finally $\rho<a$ is equivalent to both $\ell<a$ and $n-L<a$, giving the stated inequalities. The hypothesis on $D$ matters. For $(m,n,d,\ell)=(4,4,1,2)$ the middle matrix has rank three while the shortcut would predict two.

**Consequence.** For $m\le D$ and $n=\ell D$ the full rank is $m\ell$, since $T=m+\ell$ and $\rho=\min(m,\ell)$. For example, $(m,n,d,\ell)=(M,3M,M-1,3)$ gives rank $3M$ for every $M\ge1$.

## 5. Worked cases and falsification

| $(m,n,d,\ell)$ | $T$ | $(a,b,c)$ | $\rho$ | Block ranks | Total | Loss |
|---|---:|---|---:|---|---:|---:|
| $(5,5,4,1)$ | 6 | $(3,3,2)$ | 1 | 1, 1, 1, 1, 1 | 5 | 4 |
| $(4,8,3,2)$ | 6 | $(3,3,1)$ | 2 | 1, 2, 2, 2, 1 | 8 | 1 |
| $(5,15,4,3)$ | 8 | $(4,4,1)$ | 3 | 1, 2, 3, 3, 3, 2, 1 | 15 | 1 |
| $(4,7,1,2)$ | 9 | $(4,4,0)$ | 4 | 1, 2, 3, 4, 4, 3, 2, 1 | 20 | 0 |

The second row is [Noferini’s Example 4.17](https://arxiv.org/html/2512.08399v5#S4.SS3). For $(4,8,3,2)$ the two tails contain $0,4,5,6,7,8$. The four residue counts are $3,1,1,1$. There is one excess degree of freedom. The three singleton rows have rank two, leaving no shared freedom. This gives $e=1$ and $\rho=2$. The full operator has rank $2(6-2)=8$.

The [full probe](../../tools/central_rank_probe.py) (`python -m tools.central_rank_probe --full`) builds the full multiplication matrix by iterating multiplication on bivariate monomials, with exact integer elimination over the rationals. It checks $1\le m\le9$, $m\le n\le12$, $0\le d\le m+n$, $1\le\ell\le8$, plus the cubic case above. Of 7,633 operators, 5,237 have an empty range, 2,396 have at least one block and 279 have positive loss. All 17,824 existing graded blocks agree with the central-window prediction and the repository moment calculation.

Further checks cover 1,464 small prime-field cases and 2,400 combinations of arbitrary binary forms and fields. These test the profile using the actual central rank. A separate consistency sweep used the repository implementation on 460,159 blocks from 6,481 parameter draws, including 1,037 draws with a loss. The latter sweep is not an independent rank oracle. The random comparisons use seed 419.

The [additional tests](../../tests/test_central_rank.py) compare the closed subfamily with the moment calculation, probe dimensions above `10**30`, and check that a general profile invokes at most one window reduction. Run `python -m pytest tests/test_central_rank.py` for a smaller grid and the boundary cases.

### Consequence for the Jordan counts

For $d\ge1$, let $r_0=mn$ and $r_s$ be the total rank above for power $s$, taking zero when $T<2$. The number of nilpotent blocks of length exactly $s$ is $r_{s-1}-2r_s+r_{s+1}$. Each Jordan block contributes the positive part of its length minus the power to the rank. This is the rank form of the second difference in [Noferini, Theorem 4.12](https://arxiv.org/html/2512.08399v5#S4.SS3). In 225 small parameter triples the resulting counts were nonnegative and their size-weighted sums equalled $mn$. These are consistency checks only.

## 6. Scope and review gates

The structural step uses classical two-variable Hilbert functions. [Boij, Migliore, Miró-Roig and Nagel](https://arxiv.org/abs/1609.00952) discuss middle-degree tests in the related setting of linear Lefschetz maps. [Noferini](https://arxiv.org/abs/2512.08399v5) gives the specific weighted Toeplitz problem. The [repository's reduction](higher-power-rank.md) supplies the small exact rank computation. The proposed synthesis is a central-window test, quantitative profile and closed subfamily for these weighted blocks.

Before publication, ask an independent algebraist to verify the grading and transposition, the plateau argument including the constant and zero cases, the moment specialization, the triangular and Cauchy–Binet minors in Section 4 and the interpretation of a classification in Problem 4.19. Search also for equivalent formulations via apolar ideals of binary forms, finite Hankel rank profiles, annihilator ideals, and non-Lefschetz loci in higher degree. The bounded literature check in this review cannot establish priority or acceptance as a solution of a published problem.

