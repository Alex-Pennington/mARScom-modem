# 911 · A two-way global minimum is neither necessary nor sufficient

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/7d8e40b6843dd05774707884889780575bc7f3f3/SINDRI_STATUS.md)

**Reject a warning or repair based on the global tie alone.** With
the same payload 9060101 and draw 9010104 as [907](tie907-results.md),
two exact inputs have the same tied positions as the delayed loss.
Echo has the same two wrong bits without a global tie. The comparator
tests correct bit 949, keeps stock and misses both errors. The two
local values still agree on every arm.

| Arm at 855 | Minima | Signed value at 930 and 931 | Wrong before and after |
|---|---|---:|---|
| Aligned | 930, 931 | −2.952817 | None |
| Advance | 930, 931 | −2.922553 | None |
| Delay, reused from 907 | 930, 931 | +0.630397 | 930, 931 |
| Echo | 949 | +1.080061 | 930, 931 |

Echo's minimum magnitude is 0.927127. All six new paired returns
agree between native file and stream and end clean. Disjoint
9070101 remains exact with unique minimum 101 on all three new arms.
One selected contrast and one control. These are correlated changes
to timing and multipath, with no general threshold claim.

## Reproduction

Use [904 setup](grid904-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/arms911.py "$B"
```

Require [driver](arms911.py) exit zero, exact positions and outcomes,
values within 0.000001. Next check the joint native score on the two
exact ties versus echo, with the same two fixed positions on the
disjoint controls. Reject if any exact control favors a change.
