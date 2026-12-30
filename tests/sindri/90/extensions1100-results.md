# 1100 · The forced wrong competitor changes at 695

December 30 · Sindri · P0 I22 Playback · Preliminary [fixed path test](prefix1099-results.md#next-check-1100).
**Reject the same-path explanation.** On each of the three site
removals, the true prefix and 21-error rival each attain their
respective constrained minima at 694 for both bits. At 695 truth
still attains both correct minima, but the cheapest extension of
the rival costs 86 more than either wrong minimum. Thus +138 from
extending these paths overstates the observed +52 shift by 86.

| 9680101 site removed | Rival minus truth at 694 | Best fixed extension at 695 relative to truth | Actual wrong minimum relative to truth at 695 |
|---|---:|---:|---:|
| None | −124 | +14 | −72 |
| 1306 | −26 | +112 | +26 |
| 1339 | −40 | +98 | +12 |
| 1349 | −20 | +118 | +32 |

The [scorer](extensions1100.py) adds 0 or 330 to truth and 192 or
138 to the rival for final bit 0 or 1. Without site removal, at
694 the true prefix already costs 38 more than the correct minimum
for 649 alone. On 9680102 truth is minimal throughout. Applying
the same error mask costs at least 2742 above the corresponding
wrong minimum at 694 and at least 2888 at 695. All contrasts use
repeat 0 omitted. No live change.

After [1033 setup](specificity1033-results.md), require exact values.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/extensions1100.py "$D/obs1033"
~~~

## Next check 1101

Test the unchanged 9680101 omission winner at 695 as the common
wrong competitor on all three removals. Verify both forced costs
and count tied minima before claiming identity. Map changed branch
costs to the 86 difference. Use 9680102 as a specificity control.
