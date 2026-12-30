# 1065 · Triple projections restore coverage but stock retains wrong paths

December 29 · Sindri · P0 I22 Playback · Preliminary
[deletion test](support1064-results.md#next-check-1065).

The [check](stable1065.py) intersects the four sets left after removing
donors projecting each column in turn. Stock paths stay fixed.
No independent samples are created by these deletions.

| Seed | Wrong stock paths retained | Extra wrong survivors | Exact in projection intersection | Exact with stock |
|---|---:|---:|---|---|
| 10030101 | 190 | 0 | Yes | Yes |
| 10500102 | 9 | 0 | Yes | Yes |
| 10030102 | 125 | 0 | Yes | Yes |
| 10500101 | 6 | 0 | Yes | Yes |

Projection-only intersection contains exactly the true word on
each signal. None of the [one](rank1063-results.md), [five or seven](abstain1061-results.md)
error alternatives survives by projection. The one-bit error appears
only in pair 02. The other two have no projection support. Stock
alone retains the seven-error alternative. Reject stock membership
as a safeguard. These are selected signals with known length and
alignment. This is a list diagnostic without admission or delivery.

After [1062 setup](project1062-results.md), require exact counts.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/stable1065.py "$D" "$FRESH" "$MORE" "$D/cache1050" "$D/trace1023"
~~~

## Next check 1066

Apply projection-only intersection unchanged to the disjoint saved
native 9680101 and 9680102 noise traces from [1033](specificity1033-results.md).
Require a unique exact word on each. Compare stock and all-half rolling
paths. Count empty, ambiguous and incorrect sets separately. If both
pass, challenge intact 10030101 and 10030102 separately. No replays.
