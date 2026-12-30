# 1061 · Playback prefers a wrong word on both expanded lists

December 29 · Sindri · P0 I22 Playback · Preliminary
[frozen challenge](paths1060-results.md#next-check-1061).

Reject strict preference on two disjoint PCM intervals as a sufficient
integrity check. The [driver](abstain1061.py) confirms that every list
excludes the true word. It then checks each timing for a word that
beats every rival on both intervals. All three timings must abstain
for each list to pass.

| Noise seed | Legal paths tested | Winner indices at 0 / + / − | Payload errors per timing |
|---|---:|---|---|
| 10030101 stock | 190 | 180 / 180 / 180 | 7 / 7 / 7 |
| 10030101 with five-error anchor | 200 | 170 / 170 / 170 | 5 / 5 / 5 |
| 10500102 with truth removed | 9 of 10 | All abstain | No selection |

The anchor is a diagnostic edit. The second pool reuses renders
from the first, for 200 distinct renders on 10030101. The separate
negative control abstains as intended. These are correlated timings
of two selected synthetic signals. No receiver admission, EOM change
or estimate of an operational error rate.

After [1055 setup](dispute1055-results.md), require the exact table.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/abstain1061.py "$D" "$FRESH" "$MORE" "$D/cache1050"
~~~

## Next check 1062

Use [1059 saved traces](repeat1059-results.md) to project each of
the six pairs of half-feedback repeat columns together on the native
trajectory. Add each rolling donor separately to the three-timing
stock pool and compare with the union of donors. Check the 13 absent
transitions and [legal switching bound](join1058.py) on 10030101.
Require a zero bound with at least one pair, retaining reachability
on 10500102 and both exact controls. Distinguish union-only coverage.
If no pair suffices, check triples. This tests coverage only. No new
receiver runs or acceptance based on the bound.
