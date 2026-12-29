# 604aa · The mean phase increment changes both outcomes

December 29 · Sindri · P0 I03 / I01 · preliminary [604z test](rotation604z-results.md#next-diagnostic-604aa).
Unwrap each native trajectory and subtract the straight line from
zero to the final phase at symbol 39. Change only compensation for
word 9 in the two recordings of 4804433 at +8 dB.

| Compensation | Audio 6 errors | Audio 7 errors | Audio 7 distance from native |
|---|---:|---:|---:|
| Native, from 604z | 0 | 17 | 0 |
| Other line, own residual | 16 | 0 | 17 |
| Own line, other residual | 0 | 16 | 23 |
| No rotation | 0 | 0 | 17 |

Exchanging the line transfers correctness in both directions. The
residual changes the wrong positions without changing correctness.
All markers at 432 and all first passes exact. Same tracker, grid,
initial metrics and second arm. Removing rotation works here only
as a targeted ablation with foreknowledge of the failing word.
No independent receiver gain.

After 604z run
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/trend604aa.py" "$PWD/wid0-exports" word604q rotation604z trend604aa`.
[Driver](trend604aa.py) verifies the applied angles and unchanged
observations. Require exact table.

## Next diagnostic 604ab

Remove compensation from every 40-symbol word in the stock arm.
Require both selected recordings exact. Separately take index 6
(zero based) of each exact and wrong list per architecture from
[604e](disjoint604e.py), preserving the export-matched baseline and
other arm. Require an independent exact gain, no exact loss, new
wrong, changed wrong, missing delivery or marker change before any
further validation. No targeted selection in the trial receiver.
