# 1115 · The wrong-side tie resolves without changing the 701 gap

December 30 · Sindri · P0 I22 · Preliminary [tie check](retain1114-results.md#next-check-1115).
Retain 1380. In all four 9680101 site contrasts, for each of 655,
659, 660 and 661, two wrong minima tie at 700. They differ at
673, 674, 677, 682, 684, 686, 688, 692, 693, 696, 697 and 698.
At 701 only one survives. Its best extension and that of the
unique correct minimum preserve the [1114](retain1114-results.md)
gap. This tie cannot account for the earlier release reversal.

| Prefix at 700 | Excess over its forced 701 minimum for next bit 0 / 1 |
|---|---|
| Unique correct | 338 / 0 |
| First wrong, sorted by packed integer | 84 / 254 |
| Second wrong | 338 / 0 |

On 9680102 both wrong paths for 660 with no site or 1306 omitted
differ at 661–663 and remain tied. Every other control minimum
is unique. All control extensions have excess 0 / 108.
The [enumerator](survive1115.py) retains all optimal incoming
edges, traces every minimum, independently checks counts and
costs, and evaluates both extensions against the reoptimized
minima. No tie-breaking policy or change in released payloads.

After [1033 setup](specificity1033-results.md), require exact sets
and costs.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/survive1115.py "$D/obs1033"
~~~

## Next check 1116

I22, Sindri. Trace the two tied 700 paths back to the lag-36
release for each bit. Check whether the discarded or surviving
path was already optimal at release. Compare costs to the best
wrong prefix and keep both control paths separate. A later tie
alone cannot imply release-time ambiguity.
