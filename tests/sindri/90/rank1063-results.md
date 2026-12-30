# 1063 · Direct projections restore ranking but allow a one-bit wrong preference

December 29 · Sindri · P0 I22 Playback · Preliminary
[frozen challenge](project1062-results.md#next-check-1063).

Append six rolling projections to the expanded stock pool. Deduplicate
before rendering. The [driver](rank1063.py) requires strict preference
on both intervals against every rival per timing. All three timings
agreed in each cell. Indices start at zero within the tested list.

| Seed | Stock → augmented count | Full winner / errors | After removing truth, winner / errors |
|---|---:|---|---|
| 10030101 | 190 → 195 | 192 / 0 | 191 / 1 |
| 10500102 | 10 → 11 | 7 / 0 | abstained |
| 10030102 | 126 → 126 | 29 / 0 | abstained |
| 10500101 | 7 → 7 | 1 / 0 | abstained |

Reject integrity. The one-bit wrong preference persists on all three
views of 10030101, despite the two disjoint scoring intervals. The
[previous seven-error choice](abstain1061-results.md) used a smaller
list. Four selected synthetic signals and correlated timing shifts
cannot establish an error rate. No receiver or admission change.

After [1062 setup](project1062-results.md), require the exact table.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/rank1063.py "$D" "$FRESH" "$MORE" "$D/cache1050" "$D/trace1023"
~~~

## Next check 1064

Use saved traces to test support independent of one repeat column.
For each of the four signals, remove all paired additions using
column j in turn. Keep stock recombination. Require all four exact
winners to remain available under every deletion, and no wrong
winner from the truth-removed challenge to survive every deletion.
Use membership only, with no new render or receiver run. If exact
coverage fails, check whether triples excluding j restore it.
