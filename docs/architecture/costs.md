# What the shorter equation costs

The [two-seed identity](../formula-compression.md) changes what a model author writes. To measure it, compare all three outputs on the same input. A primal-only complex call would do less work.

## Identical outputs, two implementations

Run from a checkout with the core installed.

¤¤¤sh
python -m tools.benchmark --systems --iterations 20 --repeats 9
python -m tools.benchmark --iterations 1000
python -m tools.workloads --large
¤¤¤

The first command solves a family with fixed right-hand side and two diagonal perturbations. At the origin the body is

$$
A=(1+i/2)\left(I+\frac{\kappa-1}{n}\mathbf{1}\mathbf{1}^{T}\right).
$$

Its two-norm condition number is exactly $\kappa$. The [benchmark](../../tools/benchmark.py) computes $x$, $u$ and $v$ for two known diagonal matrices $B,C$. The explicit route solves $Ax=b$, $Au=-Bx$, $Av=-Cx$. The channel route places $B,C$ in the two variations and calls ¤solve_channels¤. Both reuse one factorization for three right-hand sides. The [test](../../tests/test_benchmark.py) counts calls and checks all three results against an independent inverse obtained by projecting onto the all-ones vector and its orthogonal complement. It also checks the residual of each equation.

In this local run on Windows with CPython 3.12.10, the largest absolute output error across the six cases was $5.75\times10^{-13}$ and the largest equation residual was $3.28\times10^{-12}$. Both methods achieved the same errors. The timings are microseconds per operation, with the median absolute deviation after ±.

| Dimension | Condition | Explicit construction | Channel construction | Explicit solve | Channel solve |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 1 | 1.32 ± 0.01 | 122.79 ± 1.00 | 9.66 ± 0.06 | 21.25 ± 0.25 |
| 2 | 10,000 | 1.33 ± 0.01 | 126.16 ± 3.66 | 9.36 ± 0.04 | 21.42 ± 0.64 |
| 4 | 1 | 2.74 ± 0.01 | 239.34 ± 3.70 | 24.16 ± 0.19 | 55.25 ± 0.35 |
| 4 | 10,000 | 2.74 ± 0.01 | 218.15 ± 9.65 | 23.86 ± 0.94 | 54.17 ± 0.71 |
| 8 | 1 | 6.71 ± 0.01 | 485.52 ± 6.36 | 89.58 ± 0.46 | 192.27 ± 1.05 |
| 8 | 10,000 | 6.91 ± 0.04 | 483.37 ± 1.77 | 86.70 ± 0.43 | 186.36 ± 1.88 |

The explicit derivative is especially cheap for these diagonal directions. Constructing the eight coefficients dominates the channel cost here. For dimension eight, the isolated solves peaked at 5,184 and 16,112 traced Python bytes, respectively. The JSON reports the first call in the current interpreter, then the median and spread of nine warm batches of twenty. Each memory measurement is a separate call. Interpreter startup, native library buffers and process memory are outside this comparison. Times are observations, never test thresholds.

## Where the algorithm changed

The [second workload](../../tools/workloads.py) compares the [earlier implementation](https://github.com/hoechp/ultracomplexmath/tree/f76a0c3af13ddbfad9881394cdeeca92431774c8) to 0.7.0. These are individual runs with ¤tracemalloc¤ active throughout, on the same interpreter. Values and both inverse identities were checked separately.

| Workload | Earlier seconds | 0.7.0 seconds | Earlier peak bytes | 0.7.0 peak bytes |
| --- | ---: | ---: | ---: | ---: |
| Exact inverse, 8 × 8 | 4.925 | 0.467 | 770,984 | 738,864 |
| Hermite values and slopes at 8 nodes | 1.911 | 0.022 | 2,204,864 | 56,484 |
| Midpoint integration, 320 × 400 | 8.457 | 9.340 | 11,622,768 | 243,208 |

The inverse shares the elimination across all right-hand sides. Hermite interpolation uses a single rational system with eight right-hand sides. The quadrature accumulates eight coefficients as it visits each point and retained the $10^{-120}$ mixed term on the unit square. That saved memory at a time cost. Dense multiplication also has a cost for retaining cancellations. In a separate seven-batch microbenchmark the median for a dense square changed from 11.69 to 18.20 µs, while multiplying by a single real coefficient changed from 9.57 to 4.66 µs.

For a fixed high-volume model with known derivatives, benchmark explicit equations first. Use the algebra when sharing the model across geometries, propagating branches or auditing how the two variations enter the equations matters. Keep the two channels separate when their scales are very different.
