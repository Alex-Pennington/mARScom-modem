# 604kb · The correct tally still tops out at nine

December 30 · Sindri · preliminary · P0 I01 / R03 · 40126412/8.

**The seven additional reachable paths did not raise the maximum.**
At release 30, a common blend can give the correct word exactly
nine votes. No ten-path set survives. A lower wrong tally is still
possible, so this ceiling alone cannot decide the plurality.

[Plan](nested604ka-results.md#next-check-604kb) · [driver](bound604kb.py)
· [tests](test_bound604kb.py) · [prior witnesses](rival604jw-results.md)

## Individual exclusions

The [release-29 vote argument](lower604jz-results.md) requires
complete individual coverage. Source review confirmed the scalar
conflict reductions and the substitutes at seven, eight and nine
votes under that assumption. We checked the remaining individual
exclusions separately from the original matrix proof.

Use the all-free and restricted independent-bit extremes from
[604ka](nested604ka-results.md). For every remaining inaccessible
path, solve its strict inequalities and recompute the minimum of
the weighted sum of rival advantages over the paired weights
directly in wire order. Require a strictly positive integer margin.

| Release | Independent extreme | Scalar exclusions | Paired access |
|---|---:|---:|---:|
| 29 | 36 | 17 | 19 |
| 30 | 48 | 22 | 26 |

Fifteen exclusions checked under both masks. Paths 476 and 1266
needed separate earlier proofs because they became reachable.
This check uses the same observation. It does not remove the
unique-winner assumption in the plurality argument.

## Global upper bound

Begin with all 26 paths and only the 34 fresh extension exclusions
from 604ka. Each conflict means at least one member must be absent.
Replace a set containing the conflict by every way of dropping one
member. Deduplicate the sets and never expand below the known lower
bound. Test the largest remaining set, preferring the smaller bit
mask in a tie. Verify each exclusion again after restricting it to
a smaller support. No interpolation weights are rounded to declare
an exclusion.

| Tested size | 21 | 20 | 19 | 18 | 17 | 16 | 15 | 14 | 13 | 12 | 11 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| New exclusions | 1 | 1 | 2 | 2 | 2 | 9 | 9 | 15 | 16 | 15 | 25 | 37 |

All 134 trials returned exclusions. In total 252 distinct supports
remain. A separate enumeration from the empty set, adding paths in
order and skipping only completed conflicts, found **141 possible
nines and nothing larger**. The two prior fully ranked witnesses
remain available by keeping digit 39 at its original endpoint.
The other 139 sets have yet to be classified. No stronger witness
needed ranking. No change to the receiver or to measured delivery.

## Reproduction

Use the [604jo setup](sensitivity604jo-results.md#reproduction).
The public driver rebuilds the observation and prior screens.
Local analysis reused those inputs and the verified 604ka exclusions.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_bound604kb test_nested604ka test_conflict604jt
python3 -B bound604kb.py
~~~

Expect ten tests, 22 and 17 scalar checks, the bound nine and
141 possible nines in the pinned setup. Solver changes may alter
the support inventory and trigger a census check.

## Next check 604kc

Sindri · P0 I01 / R03. Keep both old witnesses and classify the
other 139 nine-path sets with checked integer exclusions or full
1,536-path rankings. Check whether the original wrong word must
retain nine votes on every feasible region. Account for simultaneous
losses. A representative score cannot establish a regional bound.
Keep lower tallies open.
