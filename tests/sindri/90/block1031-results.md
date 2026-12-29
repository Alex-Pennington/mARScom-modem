# 1031 · Different portions of block 7 account for the two noisy repairs

December 29 · Sindri · P0 I22-P · preliminary. On [saved histories](feedback1023-results.md)
exchange stock and half-feedback sums in the [frozen ranges](region1030-results.md#next-diagnostic-1031).
Each cell gives rolling / terminal payload errors.

| Seed | Early only | Except early | Block only | Except block |
|---|---:|---:|---:|---:|
| 10030101 noisy | 0 / 0 | 14 / 13 | 0 / 0 | 25 / 25 |
| 10030102 noisy | 8 / 8 | 0 / 0 | 0 / 0 | 14 / 26 |

Early covers coded indices 1260–1355, full block 1260–1439.
Both intact controls stayed exact under every exchange. The whole
block suffices on these two histories. Changes outside the block
alone leave both stock error counts unchanged. The early exchange
alone repairs only 10030101. The [late exchange](region1030-results.md)
repairs only 10030102. No truth-free locator, new delivery or new
seed. Keep the independent [1028](cross1028-results.md) hold.

After 1023 capture run
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/block1031.py "$FRESH" "$D/trace1023"`.
[Driver](block1031.py) checks both anchors. Require exact table.

## Next diagnostic 1032

Determine whether disagreement between stock and half feedback
locates block 7 without truth. Rank all 21 complete 180-position
blocks by number of strict sign reversals and separately by total
absolute change in clipped sums. Require a unique highest block 7
on each noisy trace and no equal or greater maximum on either intact
trace. No ranking by truth or scan of thresholds.
