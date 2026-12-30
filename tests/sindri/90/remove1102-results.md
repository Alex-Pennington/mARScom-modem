# 1102 · Removing observation 1390 restores the older competitor

December 30 · Sindri · P0 I22 Playback · Preliminary [necessity test](competitor1101-results.md#next-check-1102).
Setting coded position 1390 to zero at step 695 leaves the older
21-error prefix cheaper by 52 than the 18-error alternative on
9680101. It wins both forced wrong problems uniquely. There is no
cheaper third path. The [observer](remove1102.py) reoptimizes both
final branches and counts ties for both values of each forced bit.

| Prior removal | 9680101 wrong minus correct 649 / 660 | 9680102 wrong minus correct 649 / 660 | 9680102 better wrong path advantage 649 / 660 |
|---|---:|---:|---:|
| None | −86 / −124 | 726 / 962 | 3068 / 2832 |
| 1306 | −26 / −26 | 666 / 962 | 3038 / 2742 |
| 1339 | −40 / −40 | 726 / 834 | 2922 / 2814 |
| 1349 | −20 / −20 | 726 / 836 | 2876 / 2766 |

All 32 constrained minima were unique. On 9680102 the older
mask beats the newer by 20, but both lose to other wrong paths.
Every winning prefix through step 694 is unchanged. At step 695
the three previously reverting contrasts now have six wrong positions
through 660, at 649, 651, 655, 656, 659 and 660. No such change
on either unchanged omission or on any 9680102 control.
Earlier output stays committed. No erasure or delay recommendation.

After [1033 setup](specificity1033-results.md), require exact values.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/remove1102.py "$D/obs1033"
~~~

## Next check 1103

Sindri, I22. Establish how long the effect of 1390 persists
using the same saved metrics. Find the first return to truth
and last wrong step for both bits after the erasure, check
terminal paths and collateral reversals through 660. Compare all
eight contrasts without changing live behavior.
