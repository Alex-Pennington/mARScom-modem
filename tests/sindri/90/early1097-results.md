# 1097 · None of seven terminal corrections clears the rolling errors

December 30 · Sindri · P0 I22 Playback · Preliminary [release comparison](site1096-results.md#next-check-1097).
**Reject terminal success as a proxy for rolling success.** On
9680101 without repeat 0, all seven separate changes produce exact
terminal paths. All seven still release errors at 649 and 660.
None adds a new rolling error. Both paths stay exact in all 21
matched control contrasts. This does not establish a safe delay.

| Coded site removed | Remaining released errors |
|---|---|
| 1301, 1341 separately | 649, 659, 660, 661 |
| 1306, 1339, 1349 separately | 649, 660 |
| 1309 (terminal pair tied) | 649, 651, 659, 660, 661, 665 |
| 1330 | 649, 651, 659, 660, 661 |

[Observer](early1097.py) reconstructs every release at lag 34
and every terminal bit. Same observations as 1096. No delivery
or latency change. After [1033 setup](specificity1033-results.md)
require exact sets and all terminal and control checks.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/early1097.py "$D/obs1033"
(cd tests/sindri/90 && python3 -B -m unittest test_early1097)
~~~

## Next check 1098

For the three identical two-error outcomes, inspect the last
wrong survivor and forced margins at release for 649 and 660.
Do these sites share a transition or are the two wrong releases
on different paths? Compare with unmodified omission 0 and
the exact 9680102 control. Preserve the existing lag.
