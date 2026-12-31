# 604jt · Nine to eleven correct votes at release 29

December 30 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

[Plan](extend604js-results.md#next-check-604jt) · [driver](conflict604jt.py)
· [tests](test_conflict604jt.py) · [prior witnesses](extend604js-results.md).

**At most 11 of 1,536 paths can give the correct word a unique
trellis win under a single paired blend.** Nine were attained earlier.
This narrows the previous 9–19 range. It places no lower bound on
the strongest wrong tally. A unique correct plurality remains open.

## How the bound was checked

Use the same 19 individually reachable paths and 29 released decisions
plus four ties. Enumerate all subsets larger than nine as bit masks.
Try a largest remaining subset, breaking ties by smaller unsigned
mask with path numbers in ascending order from the low bit. Each of
128 attempts returned a positive integer certificate. Recompute every
term from the scalar encoder in transmitted order. If a positive
sum of rival-minus-truth advantages stays positive even at its
minimum, some required win is impossible. Every superset containing
those same paths is excluded. No floating-point decision can prune.

The supports had size two through seven, with counts 7, 29, 46, 35,
10 and 1. Dropping entire paths and rechecking the remaining integer
terms at the original weights yields 77 distinct conflicts within
these supports (31 pairs, 36 triples, 10 quadruples). A failed
restriction removes nothing. Combine them with the 65 exclusions
already proved by 604js under the identical mask.

| Exclusions used | Size 10 left | Size 11 left | Size 12 left | Larger left |
|---|---:|---:|---:|---:|
| First 128 | 1601 | 292 | 21 | 0 |
| First 128 and earlier 65 | 1250 | 171 | 8 | 0 |
| Restricted proofs alone | 235 | 40 | 3 | 0 |
| Restricted proofs and earlier 65 | 135 | 11 | 0 | 0 |

These are remaining possibilities. None is a positive witness.
The original seed for nine is the seven-path example in 604js.
No delivery measurement, alternate order, receiver run or new signal.

## Reproduction

Use the [604jo setup](sensitivity604jo-results.md#reproduction).
The public driver rebuilds the prior sets and the nine-vote tally.
The local run reused those inputs and checked the new proofs twice,
including a replay of the search order. In this directory run

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_conflict604jt test_extend604js test_small604jr
python3 -B conflict604jt.py
~~~

Expect nine tests, 128 certified conflicts, all four rows and no
open solver result in this pass. Solver choices can change the
conflicts. Stop on changed inputs, an unverified proof or a
different final set count.

## Next check 604ju

Sindri · P0 I01 / R03. Start with the 11 remaining sets of eleven,
then the surviving sets of ten. Test each at most once and only
while it can raise the verified lower bound. Use at most 146 new
subset solves, reuse restricted proofs and rank any new maximum
over all paths. Require explicit unresolved counts or matching
bounds. Keep the rival margin question separate.
