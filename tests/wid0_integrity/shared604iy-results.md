# 604iy · A single shared mask gives the wrong word a majority

December 30 · Sindri · P0 I01 / R03 · preliminary counterexample.

**One shared choice per digit is enough.** A 28-bit error wins
840 of 1,536 paths (54.69%) on 40126412/8. No path favors truth
under this mask. Even allowing truth its own mask, its support
cannot exceed [254](reach604iu-results.md). The wrong word leads
by at least 586 votes when each proposal may use its own best
shared mask. This also excludes ranking by the existence of an
attainable majority on this list.

## Comparison with the same training paths

[Plan](couple604ix-results.md#next-check-604iy) ·
[source](shared604iy.py) · [tests](test_shared604iy.py).
For the [cut-24 leader](plurality604iq-results.md), sum both predicted
signs times the corresponding soft observations across all paths
for each digit and view. Choose the larger total, raw on equality.
This gives 26 compensated digits and 14 changes of view. Score
every path from scratch with the resulting common mask. Unlike
[604ix](couple604ix-results.md), this construction cannot retain
original wins by reverting individual paths.

All counts compare the **same wrong word** to its original 204
wins. Gains and losses below count votes for that word only.

| View | Wrong votes | States | Retained | Added | Lost | Truth votes |
|---|---:|---:|---:|---:|---:|---:|
| Raw | 69 | 42 | 65 | 4 | 139 | 1 |
| Compensated | 148 | 58 | 40 | 108 | 164 | 0 |
| Common mask | 840 | 64 | 190 | 650 | 14 | 0 |

A separate suffix search checked each of the 4,608 proposed
winners against all closed paths and found a unique maximizer
in every case. Observations are dependent. This witness favors
the wrong word by construction. It does not show how often a
receiver would choose that mask, or exclude a rule which selects
a single mask without seeing the proposals. No receiver changes.

## Reproduction

Used cached paired observations and cut-24 winners. To reconstruct
this one signal follow the [604im setup](depth604im-results.md#reproduction)
and run from this directory.

~~~sh
python3 -B -m unittest test_shared604iy
OPENBLAS_NUM_THREADS=1 python3 -B shared604iy.py
~~~

## Next check 604iz

Sindri · P0 I01 / R03. Choose the mask without using a proposed
word. For each digit and view add the absolute values of the two
sums across paths and divide by the sum of absolute observations
for both bits. Use zero for a zero denominator. Choose higher
agreement, raw on equality. Require a unique correct plurality
from multiple states on all five lists, including both exact
controls. Record changes from cut 24 on matched paths. No new
signal panel or receiver selection.
