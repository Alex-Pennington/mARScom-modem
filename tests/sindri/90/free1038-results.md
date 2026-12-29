# 1038 · Wrong terminal paths beat the reference even though rolling outputs lose

December 29 · Sindri · P0 I22-P · preliminary Playback.
[1037 plan](mixture1037-results.md#next-diagnostic-1038). Compare
re-encoded payloads against the exact full half path using each
mixture's own clipped metrics. Positive gap favors exact. The span
includes both endpoints and can contain correct bits.

| Half columns on 9680101 | Fixed rival gap | Rolling errors and span | Rolling gap | Terminal errors and span | Terminal gap |
|---|---:|---|---:|---|---:|
| 2 | 36 | 34 at 632–699 | 3452 | 35 at 632–699 | −382 |
| 3 | 96 | 32 at 636–699 | 5430 | 29 at 647–699 | −354 |
| Except 3 | 116 | 6 at 639–664 | 3798 | 0 | 0 |
| All | 488 | 0 | 0 | 0 | 0 |

Both terminal failures strictly beat the exact reference, although
the fixed rival loses. All three rolling errors cost more than the
exact path. Delayed commitment alone cannot fix these two terminal
rankings. The six-bit suffix is common in each comparison and the
differing coded sites end before the payload boundary. All outputs
and the fixed rival coincide on 9680102. No live estimates or gating.

After 1033 run
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/free1038.py "$D/obs1033"`.
[Driver](free1038.py) checks the cost differences by direct summation,
rejoining boundaries and pairwise subtraction. Require exact table.

## Next diagnostic 1039

Trace each payload decision as more coded pairs arrive on these
same eight mixtures. For each rolling versus terminal disagreement
record when the best path last disagrees with terminal. Test whether
every disagreement settles within twice the native 34-bit delay.
Also check for late reversals on bits where rolling and terminal
agree. Require native and terminal parity. No decoder modification.
