# 1064 · Both exact paired donors share column 3

December 29 · Sindri · P0 I22 Playback · Preliminary [membership test](rank1063-results.md#next-check-1064).

The [observer](support1064.py) keeps the expanded stock list fixed.
For each column j discard every added donor projecting that column.
Check membership of the previous winner without re-ranking. This
deletes projections only. Every donor still uses all stock columns
that were not projected. These tests share one received signal per seed.

| Seed and winner | In expanded stock | Supporting pairs | Surviving deletions |
|---|---|---|---|
| 10030101 exact | No | 03, 23 | 0, 1, 2 |
| 10030101 one-bit wrong | No | 02 | 1, 3 |
| 10500102 exact | Yes | None | All |
| 10030102 exact | Yes | All six | All |
| 10500101 exact | Yes | All six | All |

Reject paired support alone. Removing column 3 from the projection
options loses the exact 10030101 word. The triple 012 restores it.
This is a coverage observation on selected synthetic signals only.
No claim about delivery or admission.

Use [1062 setup](project1062-results.md) and require the exact table.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/support1064.py "$D" "$FRESH" "$MORE" "$D/cache1050" "$D/trace1023"
~~~

## Next check 1065

Build the full pair and triple support sets. Require all four exact
words to survive every single projection-column deletion. Count
all erroneous survivors separately for stock and added words.
Test the known one-, five- and seven-error alternatives explicitly.
If stock membership alone preserves a wrong choice, test how many
exact words would be lost by requiring projection support alone.
No receiver or admission changes.
