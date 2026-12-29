# 1037 · Positive pairwise gaps do not predict free decoder decisions

December 29 · Sindri · P0 I22-P · preliminary Playback.
[1036 design](influence1036-results.md#next-diagnostic-1037). Apply
the indicated half-feedback columns, sum and clip to ±127, and
recompute the rolling and terminal decisions without a path list.
These are payload errors on saved projections, with no EOM decision.

| 9680101 half columns | Fixed gap | Rolling errors | Terminal errors |
|---|---:|---:|---:|
| None | −234 | 29 | 32 |
| 0 | −298 | 26 | 28 |
| 1 | −130 | 23 | 27 |
| 2 | 36 | 34 | 35 |
| 3 | 96 | 32 | 29 |
| All | 488 | 0 | 0 |
| Except 0 | 530 | 0 | 0 |
| Except 1 | 366 | 0 | 0 |
| Except 2 | 176 | 0 | 0 |
| Except 3 | 116 | 6 | 0 |

Reject the positive-gap implication. Three of seven positive mixtures
are wrong rolling, two terminal. All ten 9680102 controls remain exact.
Mixtures share data and are not independent trials.

| Noisy recording | Stock | Only 2 | Only 3 | All |
|---|---|---|---|---|
| 10030101 | 25 / 25 | 31 / 35 | 16 / 23 | 0 / 0 |
| 10030102 | 14 / 26 | 0 / 0 | 0 / 0 | 0 / 0 |

Rolling / terminal errors. Both intact recordings give 0 / 0 throughout.
Neither individual substitution generalizes. No change to delivery.

After [1034 setup](held1034-results.md) run
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/mixture1037.py "$FRESH" "$D/trace1023" "$D/obs1033"`.
[Driver](mixture1037.py) uses the 1036 masks. Require exact tables.

## Next diagnostic 1038

On 9680101 masks 4, 8 and 7, score the actual terminal and rolling
outputs against the full half reference. Compare to the fixed rival
and localize all differing payload bits. Test whether each terminal
failure beats the reference even after re-encoding, and whether the
rolling-only error costs more. Include full half and exact 9680102
controls. Treat any truncated boundary or tie separately.
