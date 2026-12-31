# 604ju · Exactly nine correct votes are attainable at release 29

December 30 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**The maximum is nine of 1,536 paths.** This fixes the correct
tally ceiling, leaving the best achievable margin unknown. Two
[604js](extend604js-results.md) vectors reached the same nine
correct paths, 125, 253, 407, 547, 644, 873, 974, 1010 and 1315.
The original wrong word received 190 and 185 votes respectively.
The winning wrong words received 264 and 266. Both vectors have
fully ranked unique winners. Neither changes delivery.

[Plan](conflict604jt-results.md#next-check-604ju) · [driver](maximum604ju.py)
· [tests](test_maximum604ju.py) · [integer verification](conflict604jt.py).

## Upper bound

Enumerate combinations independently of the first pass bit-mask
search. Test larger groups first, breaking ties lexicographically.
Only a conflict proven by integer replay may remove a group.
Each new proof also permits smaller conflicts if their retained
terms still give a strictly positive minimum.

| Paths | Starting sets | New exclusions | Removed by new conflicts | Open |
|---:|---:|---:|---:|---:|
| 11 | 11 | 3 | 8 | 0 |
| 10 | 135 | 11 | 124 | 0 |

A second census over all subsets of the 19 individually reachable
paths confirms no set larger than nine survives. Of 653 nine-path
sets entering this step, 81 remain possible. This last count is
an upper bound. At least one is feasible from the earlier witnesses.
Tests constrain only the named paths, so a larger tally cannot
evade an exclusion by adding more correct paths. The bound applies
to one common paired blend with 29 strict decisions and four ties
free. This is a selected observation, with no new receiver data.

## Reproduction

Use the [604jo setup](sensitivity604jo-results.md#reproduction).
The driver rebuilds both previous bounds. The local check reused
their verified witnesses and certificates. From this directory run

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_maximum604ju test_conflict604jt test_extend604js
python3 -B maximum604ju.py
~~~

Require ten tests, maximum nine, the two table rows and exactly
81 nine-path sets surviving in the pinned environment. Solver
choices can affect intermediate proof supports.

## Next check 604jv

Sindri · P0 I01 / R03. Reuse the known nine-path set. Classify
the other 80 possible sets using verified exclusions or strict
witnesses. Rank each distinct new witness on all 1,536 paths.
Any remaining possibility needs an explicit count. A losing
witness alone cannot exclude an entire region.
