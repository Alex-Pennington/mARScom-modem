# 1117 · The wrong prefix drops out at 695, independently of bit correction

December 30 · Sindri · P0 I22 · Preliminary [persistence test](backtrace1116-results.md#next-check-1117).
On all 9680101 contrasts the unique wrong winner for 655 at its
lag-36 release stays optimal among wrong paths through 694.
It falls 54 behind at 695, never returning through 2339.
With no extra omission the wrong bit still wins throughout.

| Additional omission | First strict correct from 691 | Tied bits at steps |
|---|---|---|
| None | Never | None |
| 1306 | 692 | None |
| 1339 | 695 | 692, 693 |
| 1349 | 692 | None |

The [trace](prefix1117.py) continues the best wrong prefix in
its final state, comparing each step to a separately forced path.
On 9680101 the two wrong minima tied at 700 were 104 and 106
behind at 691. At 695 the first is optimal and the second is 42
behind. At 699 both are 16 behind. The 9680102 controls favor the
correct bit from 691 onward without ties. Their 691 wrong winner
drops out at 692, excess 22. A prefix change cannot serve as a
reliable signal of correctness.

After [1033 setup](specificity1033-results.md) require exact values.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/prefix1117.py "$D/obs1033"
~~~

## Next check 1118

I22, Sindri. The 699 excesses already imply a distinct wrong
winner on 9680101. Quantify its extension loss and the separate
coded contributions at 700 that overcome the two 16-unit deficits.
Verify path multiplicities and costs, including the control.
