# 1101 · Five coded observations explain the 86 cost difference

December 30 · Sindri · P0 I22 Playback · Preliminary [forced identity test](extensions1100-results.md#next-check-1101).
On 9680101 the unchanged omission winner at 695 is the **unique**
minimum forcing either 649 or 660 wrong across all three site removals.
Its 18 wrong positions are 649, 651, 655, 656, 659, 660, 661, 665,
668, 673, 674, 677, 682, 684, 686, 688, 692 and 693.
The [observer](competitor1101.py) counts ties through merged states
and across final states. Each of the 16 constrained problems has
exactly one winner. All costs match the independent forced solver.

| Coded position | 1370 | 1371 | 1376 | 1385 | 1390 | Sum |
|---|---:|---:|---:|---:|---:|---:|
| Extended 21-error path minus 18-error winner | −90 | +40 | −54 | +52 | +138 | +86 |

The older path is cheaper by 52 through 694. Position 1390 reverses
their order. The same mask on 9680102 is never optimal. Its excess
cost for 649 / 660 is 3088 / 2852 unchanged, 3058 / 2762 without
1306, 2942 / 2834 without 1339 and 2896 / 2786 without 1349.
This explains a saved-metric contrast only. No live intervention.

After [1033 setup](specificity1033-results.md), require exact counts
and costs. Unit tests also check exhaustive short paths and ties.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/competitor1101.py "$D/obs1033"
(cd tests/sindri/90 && python3 -B -m unittest test_competitor1101)
~~~

## Next check 1102

Does removing 1390 alone eliminate the switch between these two
wrong competitors without creating a third cheaper rival? Check
both forced wrong bits and the correct minima at 695, including
all ties, across the same eight contrasts. Report earlier released
positions separately. No new signal or delay adjustment.
