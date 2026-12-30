# 1099 · One further step changes 21 decisions on a single winning path

December 30 · Sindri · P0 I22 Playback · Preliminary [694 to 695 comparison](transitions1098-results.md#next-check-1099).
On 9680101 with repeat 0 omitted, each of the three site removals
restores the entire prefix through 695. The [observer](prefix1099.py)
independently sums both winning costs and compares the two constrained
minima for each target. Positive gaps favor truth. Positions start at zero.

| Removed site | 9680101 gap at 694 → 695 for 649 | For 660 | Errors at 694 → 695 | 9680102 gaps for 649 / 660 at both steps |
|---|---|---|---|---|
| None | −86 → −72 | −124 → −72 | 21 → 18 | 726 / 962 |
| 1306 | −26 → 26 | −26 → 26 | 21 → 0 | 666 / 962 |
| 1339 | −40 → 12 | −40 → 12 | 21 → 0 | 726 / 834 |
| 1349 | −20 → 32 | −20 → 32 | 21 → 0 | 726 / 836 |

All three removals change 649, 651, 655, 656, 659 and 660 through
the prior release, plus 661, 665, 668, 673, 674, 677, 682, 684,
685, 686, 687, 688, 689, 692 and 694. With no removal only 685,
687, 689, 693 and 694 change. All 9680102 prefixes remain exact.
This comparison of saved metrics cannot repair bits already emitted.
Do not change live delay or erase samples.

After [1033 setup](specificity1033-results.md), require the table
and changed sets exactly.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/prefix1099.py "$D/obs1033"
~~~

## Next check 1100

Sindri, I22. Test whether the shared +52 forced gap shift comes
from extending the same two paths. At 694 and 695 score the true
prefix and the observed 21-error rival with both final branches.
Compare those costs to forced minima for 649 and 660 separately
on all eight contrasts. Report any cheaper path, including controls.
A matching gap alone cannot prove path continuity.
