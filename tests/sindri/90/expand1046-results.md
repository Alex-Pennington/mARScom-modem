# 1046 · Expanded Playback lists leave one ambiguous timing

December 29 · Sindri · P0 I22 Playback · Preliminary diagnostic.
[Procedure](halves1045-results.md#next-diagnostic-1046) · [driver](expand1046.py).
Deduplicate rolling outputs and three lowest-cost full prefixes at
each of the three timings. No third/fourth cutoff ties on 18 inputs.
Compare each distinct pair using [1045](halves1045.py) independently
on each timing's noisy interval. Require a strict win against every
rival on both sides of the difference-energy split.

| Seed | Distinct words | Exact rolling outputs | Exact unique winners | Unresolved |
|---|---:|---:|---:|---:|
| 9400101 | 8 | 2 | 2 | 1 |
| 9400102 | 7 | 1 | 3 | 0 |
| 9450101 | 5 | 3 | 3 | 0 |
| 9450102 | 7 | 0 | 3 | 0 |
| 9680101 | 10 | 0 | 3 | 0 |
| 9680102 | 4 | 3 | 3 | 0 |

Both targeted omissions were resolved on all three timings. All nine
exact controls stayed exact. The other eight exact preferences and
one abstention are conditional on six selected source seeds with
three correlated observations each. The three estimates share a
candidate pool. These are neither new decodes nor independent
deliveries. The scorer has the true impairment interval, fixed message
length and matched transmitter. No deployable candidate or ARM trigger.

On 9400101 positive quarter sample, the third rival differs by just
one bit from truth. The two sides disagree at cosine gaps below
0.0000001 in magnitude. The native win against this rival also rounds
to zero on one side at eight decimal places. Do not interpret this
as robust separation.

## Reproduction

Use [1045 setup](halves1045-results.md) with unmodified caches.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/expand1046.py "$D" "$QUARTER" "$HELD"
```

Require exact counts, winner indices 0, 0, 0, 4, 8 and 0 by row
except the unresolved comparison. Decide before rounding.

## Next diagnostic 1047

On 9400101 compare the fraction of pairwise difference energy inside
the known interval for both one-bit rivals. Test whether splitting on
the whole waveform without delay or gain fitting resolves the ambiguous
pair and preserves all nine exact comparisons. Use archived 1003
native inputs with their own rolling plus three terminal words as
disjoint controls, including any list omissions. Reject a reliability
claim on any wrong winner.
