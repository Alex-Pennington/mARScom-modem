# 1107 · Observation 1383 pays the cost of switching wrong paths

December 30 · Sindri · P0 I22 · Preliminary [branch comparison](extend1106-results.md#next-check-1107).
On 9680101 the incoming wrong path is 28 more costly through 690.
Of the two new observations, only 1383 distinguishes it from the
best extension of the preceding wrong winner. It saves 134 for a
net 106. Setting this observation to zero restores the old wrong
predecessor in all four contrasts. Correct minima are unchanged.

| Additional removal after omitting repeat 0 | Wrong minus correct at 655 before → after | 9680102 both |
|---|---:|---:|
| None | −136 → −30 | 1016 |
| 1306 | −38 → 68 | 972 |
| 1339 | −52 → 54 | 990 |
| 1349 | −32 → 74 | 1016 |

[Observer](branch1107.py) independently sums both forced paths
and checks branch differences. All post-removal minima are unique.
Neither minimum changes in the four control contrasts. This is a
selected cause of the lag-36 failure. It does not justify suppressing
a sample, changing delay or inferring a delivery benefit.

After [1033 setup](specificity1033-results.md), require exact table.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/branch1107.py "$D/obs1033"
~~~

## Next check 1108

Sindri, I22. Does 1383 also support later correct releases?
Compare all lag-34 and lag-36 decisions before and after its
removal on the eight original contrasts, including terminal
truth and all changed positions. Reject suppression for any
collateral harm. No live adjustment.
