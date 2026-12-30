# 604bc · A common set of energy weights cannot recover all three targets

December 30 · Sindri · P0 I01 / I04 · Preliminary [static weighting test](energy604bb-results.md#next-check-604bc).
**Stop searching for a single nonnegative weight vector shared by
these blocks for raw symbol energy.** Two of the three target pairs
already contradict that model. The six separate finite comparisons
admit a weight vector each. This does not establish that a blind
receiver could choose them or that they would beat every other word.

## Test

For each valid rival subtract the truth's 15 per-finger energies
from the rival's. Energies are summed over all 40 re-encoded digits.
Divide by the block's mean truth energy for the shared test, a single
positive constant per block. Seek nonnegative weights summing to one
that minimize the maximum rival advantage. In the dual problem,
mix the rival rows to maximize their minimum component. A strictly
positive component on every finger proves at least one rival beats
truth for every such weighting. The mixture is a proof device only.

[Individual solver](static604bc.py) includes stock, both teachers,
both union proposals, three energy winners and the 820 one- and
two-bit alternatives to truth. Deduplicate and remove truth.
Individual tests divide each column by its own truth energy.
That preserves feasibility within a block but is unsuitable for
sharing weights. The [joint solver](shared604bc.py) uses only the
block scale. It rounds mixture coefficients to multiples of 1e−7,
renormalizes and recomputes the witness directly by summing squared
real and imaginary components. Lower and upper bounds agree within
1e−5. These are numerical bounds on saved observations.

| Individual seed | Rivals | Minimax advantage |
|---|---:|---:|
| 4803830 | 826 | −0.0141970 |
| 4802302 | 825 | −0.0212656 |
| 4905275 | 826 | −0.0227663 |
| 4803156 | 826 | −0.0653371 |
| 4904881 | 826 | −0.0595758 |
| 4906350 | 825 | −0.1294142 |

| Common weights | Rounded lower bound | Upper bound |
|---|---:|---:|
| 4803830 and 4802302 | −0.0108699 | −0.0108699 |
| 4803830 and 4905275 | +0.0014798 | +0.0014798 |
| 4802302 and 4905275 | +0.0058325 | +0.0058326 |
| Three targets | +0.0088930 | +0.0088930 |
| Three controls | −0.0593097 | −0.0593097 |
| All six | +0.0123665 | +0.0123665 |

The strongest two-target conflict uses eight rival rows. Both
conflicts include 4905275. Settings and outcomes are confounded.
This conclusion is limited to a common static vector, uncollapsed
energy and these observed blocks. It does not exclude coherent,
time-varying or input-dependent scoring. No new delivery.

After [604ax capture](source604ax-results.md) use SciPy 1.17.0.
Require exact counts and bounds within 1e−5.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -B "$PYTHONPATH/static604bc.py" source604ax
python3 -B "$PYTHONPATH/shared604bc.py" source604ax
python3 -B -m unittest test_static604bc
~~~

## Next check 604bd

Sindri, I01. Add the best two paths per start from the energy
decoder for each singleton, union and all-finger masks. Test
per-block feasibility again, verifying each positive witness
against direct sums. Positive bounds disprove even a block-specific
static weighting for that target. Negative ones remain inconclusive.
Keep the three controls separate. No decoder selection by truth.
