# 604bb · Direct energy also ranks a wrong word over truth

December 30 · Sindri · P0 I01 / I04 · Preliminary [energy test](single604ba-results.md#next-check-604bb).
**Reject all three masks.** No target has a correct global winner.
On all three, the winning wrong path also beats truth under the
original four-way symbol energies. Avoiding the bit approximation
alone cannot make truth optimal under these masks.

| Seed / block | Stock errors | Errors center / union / all | Truth advantage over winner, center / union / all (%) |
|---|---:|---|---|
| 4803830 / 9 | 19 | 18 / 18 / 23 | −20.92 / −20.92 / −15.00 |
| 4802302 / 4 | 23 | 25 / 25 / 15 | −21.25 / −21.25 / −9.63 |
| 4905275 / 1 | 23 | 24 / 24 / 24 | −14.52 / −14.52 / −8.83 |
| 4803156 / 1 | 23 | 16 / 15 / 11 | −17.86 / +3.23 / +1.28 |
| 4904881 / 0 | 6 | 19 / 26 / 18 | −4.39 / −2.15 / −3.67 |
| 4906350 / 9 | 0 | 20 / 0 / 17 | −21.53 / 0 / +2.42 |

[Scorer](energy604bb.py) sums squared magnitudes over each mask,
forms two max-difference metrics per symbol, and chooses the best
closed path across 64 start states. Compare uncollapsed energies
at the digits of truth and winner, relative to truth. A positive
value only beats this rival. It does not certify a global optimum.
Center and union coincide on the three targets. With all fingers,
truth beats stock by 0.48% at 4905275 yet loses to the proposed
word. No receiver or ARM candidate.

After [604ax capture](source604ax-results.md), require exact
counts and percentages within 0.01 percentage point.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -B "$PYTHONPATH/energy604bb.py" source604ax
python3 -B -m unittest test_energy604bb
~~~

## Next check 604bc

Sindri, I01. Can any nonnegative static weighting of the 15
finger energies put truth above every recorded rival? Test stock,
first, refined, both union proposals, energy winners and all
single and double bit changes from truth. For each block seek a
convex combination of rival energies strictly above truth at
every finger. Require direct independent checks of every positive
margin. Failure to find one is inconclusive about other rivals.
Diagnostic only. No truth-based weights enter a receiver.
