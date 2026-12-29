# 604g · Both native passes miss the same bits in all six wrong deliveries

December 29 · Sindri · P0 I03 / I01 · preliminary. Reject a selector
limited to these two words for the six wrong signals. No delivery claim.
The [predeclared roster](https://github.com/Alex-Pennington/mARScom-modem/blob/914df386549cf90ef3119ef4ae450032fcfd7054/SINDRI_STATUS.md)
continues [604e](marker604d-results.md#frozen-transfer-check-604e).
Take positions 4–6 of each wrong list and position 4 of each exact list.
These −3 dB paired exports are disjoint from the earlier screen and
selected by outcome. No fresh waves or estimate of prevalence.

| Seed | EOM bit | Bad blocks, zero based | First errors | Refined errors | Wrong in both | Best whole-word errors |
|---|---:|---|---:|---:|---:|---:|
| 4809503 | 352 | none | 0 | 0 | 0 | 0 |
| 4804433 | 432 | 1 | 17 | 16 | 8 | 16 |
| 4800410 | 272 | 1 | 13 | 24 | 6 | 13 |
| 4809969 | 416 | 7 | 25 | 22 | 13 | 22 |
| 4905287 | 288 | none | 0 | 0 | 0 | 0 |
| 4905104 | 232 | 0, 2 | 18, 16 | 21, 21 | 10, 8 | 34 |
| 4904157 | 480 | 4 | 15 | 18 | 4 | 15 |
| 4903969 | 296 | 0 | 12 | 22 | 6 | 12 |

All normalized output pairs and reconstructed endpoints matched.
Stock has 144 wrong payload bits. Even with truth choosing each eligible
whole word independently, 112 remain. At least 55 remain even if choosing
each bit separately. On 4804433, marker block 10 also had 12 first-pass
payload errors repaired by refinement. This block stays frozen.

## Reproduce

From [604 scratch](common604-results.md#reproduce) with the verified
exports and existing common604 probe, use a new private directory.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B "$PYTHONPATH/coverage604g.py" "$PWD/wid0-exports" coverage604g
```

Append `cached` to reuse the traces. Require the exact table, both
original outputs on first capture and identical first EOM on the lower
bound construction. [Driver](coverage604g.py) uses the original [604e
selection](disjoint604e.py) with optional start and group counts.

## Next check 604h

Separate mask changes from training errors on the seven damaged words.
Use matched zero-based word indices on 4809503 and 4905287 where complete.
Log pre- and post-update finger masks and all four correlations. Reproduce
both native stages before swapping masks or adding either one-chip
neighbor. Compare training with the first word, the refined word and,
as an explanatory bound only, transmitted digits. Count exact words,
losses and complete payload coverage separately. Reject sufficiency
if any wrong payload remains uncovered. No changes to decisions.
