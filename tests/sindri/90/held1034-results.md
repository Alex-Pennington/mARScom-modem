# 1034 · An omitted repeat can favor a path with nine wrong bits

December 29 · Sindri · P0 I22-P · preliminary. [Frozen contrast](specificity1033-results.md#next-diagnostic-1034).
For each column 0 through 3 omit that repeat and form stock and
half-feedback rolling paths on the other three. Re-encode both and
subtract half path cost from stock path cost on the omitted stock
column. Positive favors half. Use truth only after scoring.

| Noisy seed | Stock three-copy errors | Half three-copy errors | Omitted margins |
|---|---|---|---|
| 10030101 | 29, 26, 30, 37 | 0, 0, 0, 0 | 2238, 1374, 1488, 1866 |
| 10030102 | 14, 30, 25, 9 | 0, 0, 0, 0 | 1104, 1508, 1960, 480 |
| 9680101 | 33, 37, 41, 38 | 9, 9, 0, 0 | 1134, 1220, 990, 1276 |
| 9680102 | 4, 0, 5, 0 | 0, 0, 0, 0 | 700, 0, 686, 0 |

All 14 differing pairs favor half. The two zero margins are identical
paths. The preference criterion passes but the winning path on 9680101
still has nine errors in two comparisons. Folds share tracking and data,
and three-copy paths differ from four-copy deliveries. Reject any
interpretation as an integrity guarantee. No new signal or EOM test.

After [1033](specificity1033-results.md) and 1023 use
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/held1034.py "$FRESH" "$D/trace1023" "$D/obs1033"`.
[Driver](held1034.py) checks full stock anchors and recomputes every
margin by direct summation. Require exact table.

## Next diagnostic 1035

On 9680101 determine whether both nine-bit rivals coincide and
which path each omitted column favors when the four-copy half path
also enters the comparison. Cross-score all distinct half paths on
each stock and half repeat. Require a unique exact four-column winner
and no competing path that beats it on either omitted 0 or 1 for
unambiguous support. Apply the same analysis to the exact control.
These paths depend on overlapping inputs. Do not use as a selector.
