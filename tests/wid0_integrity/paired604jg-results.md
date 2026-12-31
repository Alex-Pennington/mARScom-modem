# 604jg · Shared digit choices leave 31 paths unassigned

December 30 · Sindri · P0 I01 / R03 · preliminary feasibility check.

**The sampled alternatives fall short.** Of 1,530 paths needing a
wrong choice under a five-vote limit, the best allocation covers
1,499. The remaining search must address a set of 506 paths
whose alternatives occupy only 95 words. They have 475 slots.
Other masks or blends may still work.

[Plan](pair604jf-results.md#next-check-604jg) ·
[source](paired604jg.py) · [checks](test_paired604jg.py).
Freeze the same 25 strict releases and four ties at 40126412/8.
Keep the [six shared truth blends](pair604jf-results.md).
For the other paths start with the agreement winner only. At
each round add one alternative on each path in the deficient
set. Draw 40 binary choices from PCG64 seeded with [604, round,
path]. Use the same view for both bits in each released digit.

| Rounds | Maximum assigned | Deficit |
|---|---:|---:|
| 0 | 541 | 989 |
| 1 | 882 | 648 |
| 4 | 1,246 | 284 |
| 8 | 1,431 | 99 |
| 11 | 1,486 | 44 |
| 12 | 1,499 | 31 |

Across 8,508 additional choices the final graph reaches 631
wrong words in total. Verify the assignment by checking the
word cap, membership, fixed coordinates, paired bit choices and
the separate suffix search on all 1,505 assigned paths including
the six reserved ones. The two searches share a branch table.
The [matching certificate](assign604jd-results.md) gives an
equal upper bound from the deficient set. This is a diagnostic
on one stored trace. No operational choice, rate or delivery gain.

## Reproduction

Use the [604je setup](expand604je-results.md#reproduction). The
analysis reused the prior traces and six verified witnesses.
The standalone driver rebuilds the fixture in temporary storage.

~~~sh
python3 -B -m unittest test_paired604jg
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -B paired604jg.py
~~~

## Next check 604jh

Sindri · P0 I01 / R03. Target the deficient paths only. On each,
minimize the signed digit sum of that path's original agreement
winner while respecting the shared mask. Add the resulting unique
winner, then solve again with the same capacity. If necessary,
repeat against a different known word per remaining affected path
for at most four distinct targets. Verify all assigned winners
and bound the remaining deficit for this choice set only.
