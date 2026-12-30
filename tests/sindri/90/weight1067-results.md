# 1067 · Quarter feedback restores the missing path with column 3 unchanged

December 29 · Sindri · P0 I22 Playback · Preliminary
[coverage test](disjoint1066-results.md#next-check-1067).

The [observer](weight1067.py) reproduces stock and half-feedback
rows exactly, then varies columns 0–2 together while keeping 3 at
stock. Add the resulting direct word to the deletion set for column
3 only. The other three sets are fixed. The legal bound applies to
the augmented column 3 set, the intersection to direct words only.

| 9680101 addition | Direct errors | Legal words | Minimum errors | Absent transitions | Intersection |
|---|---:|---:|---:|---:|---|
| None | — | 22 | 5 | 17 | Empty |
| 0.25 | 0 | 38 | 0 | 0 | Exact only |
| 0.75 | 25 | 31 | 5 | 17 | Empty |
| Both | 0 and 25 | 51 | 0 | 0 | Exact only |

On 9680102 both additions and the original set yield the same one
exact word throughout. Keep 0.25 for a symmetric test. This analysis
targets a known failed column on one signal. It gives no estimate of
receiver gain. No EOM decision or independent admission test.

After [1033](specificity1033-results.md), require exact counts.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/weight1067.py "$D/obs1033"
~~~

## Next check 1068

Generalize without a preferred column. For each deletion j add a
quarter-weight projection of the other three to that deletion set.
Compare against the original four-way intersection on the two 968
signals, the four 1065 signals and intact 10030101 and 10030102
separately. Require exact singleton sets on all eight and no wrong
survivors. Use saved native observations only. If this holds, test
a separate held-out signal before considering any receiver integration.
