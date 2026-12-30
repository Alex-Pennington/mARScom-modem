# 1058 · Even unrestricted legal donor switching misses the correct path

December 29 · Sindri · I22 Playback · Preliminary
[bound](segment1057-results.md#next-check-1058). At each bit take
the union of observed transitions from the six-bit encoder state
and permit any switch at the same state. Start at zero and leave
the terminal state free. Accumulate both the minimum number of
errors and the total number of distinct paths. Truth is used only
for this offline bound.

| 10030101 donors | Paths | Minimum errors | True transitions absent at bits |
|---|---:|---:|---|
| Stock 12 | 190 | 7 | 657–661, 668–675 |
| Plus 1055 anchor | 200 | 5 | 657–661, 668–672 |
| Plus 1049 projection | 269 | 0 | none |

On exact 10030102 all three sets gave 126 paths with minimum zero.
The [1057](segment1057-results.md) individual bit coverage does
not imply that each required state and bit occur together. Reject
stock path recombination as a sufficient repair. Even after adding
the five-error word, no legal sequence of donor switches improves
it. No new receiver decisions or independent gains.

After [1049 setup](offer1049-results.md), use the [driver](join1058.py)
and [exhaustive short checks](test_join1058.py). Require exact table.

```sh
(cd tests/sindri/90 && python3 -B -m unittest test_join1058)
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/join1058.py "$D" "$FRESH" "$MORE" "$D/trace1023"
```

## Next check 1059

For each native record, change only one repeat column to half
feedback and add its rolling path to the original stock timing pool.
Measure the same legal-switch bound for each column and the union
of all four single-column paths. Compare noisy 10030101 and 10500102
with 10030102 and 10500101. Require zero distance on both omissions
and intact exact controls for a common column. If none passes,
distinguish unavailable transitions from ranking before further work.
