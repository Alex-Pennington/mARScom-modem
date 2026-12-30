# 1059 · One repeat at a time leaves the missing transitions unchanged

December 29 · Sindri · P0 I22 Playback · Preliminary
[scope](join1058-results.md#next-check-1059). Reconstruct stock and
half-feedback repeat rows on each native timing trajectory. In
each donor change one column and decode the rolling path. Add each
donor to the three-timing stock pool separately and then all four
together. Compute the legal-switch lower bound in payload bits.

| Noise seed | Donor errors, columns 0 to 3 | Stock bound | With any single / all four |
|---|---|---:|---|
| 10030101 | 18, 15, 31, 16 | 7 | 7 / 7 |
| 10500102 | 10, 10, 10, 10 | 0 | 0 / 0 |
| 10030102 | 0, 0, 0, 0 | 0 | 0 / 0 |
| 10500101 | 0, 0, 3, 0 | 0 | 0 / 0 |

Reject single-column coverage. Even the combined pool lacks all
13 required transitions previously absent on 10030101. Column 2
also produces a wrong path on 10500101 despite the pool containing
truth. **10500102 differs.** None of its seven stock words is exact
but a legal recombination is exact. The bound uses known truth and
does not select that path. No EOM decision or new receivers.

Use [1055](dispute1055-results.md) and [1049](offer1049-results.md)
caches. Run the [driver](repeat1059.py) and require the table.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/repeat1059.py "$D" "$FRESH" "$MORE" "$D/cache1050" "$D/trace1023"
```

## Next check 1060

Count every distinct legal stock path on 10500102, 10500101 and
10030102 without true bits. Cap at 256 per signal. For bounded pools
re-render the alternatives and require a unique strict two-interval
winner across all timings. Require the missing word recovered and
both exact controls preserved. Keep 10030101 as a proven coverage
failure. Do not infer acceptance from these selected signals.
