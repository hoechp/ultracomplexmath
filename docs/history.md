# History and attribution

[Documentation](README.md) · [Compatibility](compatibility.md)

Ultracomplex Math originated as Philipp Kolodziej's [Java project](https://github.com/hoechp/ultracomplexmath/tree/954c19190ea862ee93e5e1a18295cc15f69649dd). The Python project preserves the full commutative complex/split-complex/dual algebra, its geometric motivation and author attribution. The owner selected the [0BSD license](../LICENSE).

## One operation, three geometries, one field

The [Java README](https://github.com/hoechp/ultracomplexmath/blob/954c19190ea862ee93e5e1a18295cc15f69649dd/README.md#L4-L69) begins with three pictures of a single function. Change the multiplication rule for the second coordinate and cosine paints three different planes. Then follow the exponential. The unit circle, a branch of the unit hyperbola and a straight line are the first three trajectories of the same power series.

A second question follows. What can one compute when all three units commute and their products survive? The answer needs more than placing three numbers side by side. For instance, multiplying a complex phase by the split generator makes two phases run in opposite directions. A seed in the mixed direction $\varepsilon ij$ carries their relative change. You can [try one input on all three planes](https://rawcdn.githack.com/hoechp/ultracomplexmath/acf18a75a7488e25097c81bfdcbb2d4382e55a75/docs/gallery/field-loops.html#origins) or [follow all eight coefficients](focus.md).

The original author also proposed assigning one such value to every point in space and time, and invited attempts to test whether that could simplify physics. Today [UltraField](fields.md) separates four independent coordinates from eight coefficients of the value. Their counts have different meanings. There is no inference of additional spatial dimensions from the coefficient count.

Three ways to test the idea now are to derive a shorter [Maxwell evolution](maxwell.md), test a predicted [exchange of foci](focus.md) against an independent reconstruction, and measure the [cost of propagating two sensitivities](architecture/costs.md). The first uses a classical representation. The second asks what a local observation can recover about a path. The third exposes a practical tradeoff. Each question has a concrete calculation that can fail.

For the relation to other terminology, see [bicomplex numbers, dual bicomplex numbers and the three conjugations](research/notation.md).

## Pinned records

| Historical record | Pinned source |
| --- | --- |
| Migration decisions | [migration.md](https://github.com/hoechp/ultracomplexmath/blob/fb4870cbf8a47a89b4ac10cf3ff34f37fe0cc541/docs/migration.md) |
| Original inventory | [inventory.md](https://github.com/hoechp/ultracomplexmath/blob/fb4870cbf8a47a89b4ac10cf3ff34f37fe0cc541/docs/inventory.md) |
| Previous audit | [audit.md](https://github.com/hoechp/ultracomplexmath/blob/fb4870cbf8a47a89b4ac10cf3ff34f37fe0cc541/docs/audit.md) |
| Original README transcription | [historical-readme.md](https://github.com/hoechp/ultracomplexmath/blob/fb4870cbf8a47a89b4ac10cf3ff34f37fe0cc541/docs/historical-readme.md) |
| Earlier research review | [research/](https://github.com/hoechp/ultracomplexmath/tree/fb4870cbf8a47a89b4ac10cf3ff34f37fe0cc541/docs/research) |
| Complete pre-separation code | [0.3.0 snapshot](https://github.com/hoechp/ultracomplexmath/tree/fb4870cbf8a47a89b4ac10cf3ff34f37fe0cc541) |

The [change log](../CHANGELOG.md) records releases; [scope](scope.md) explains the separation of unrelated algorithms. No repository history was rewritten. Mathematical Java fixtures remain part of the current test suite under `tests/fixtures`, with capture tools in `tools/`.
