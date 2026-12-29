# 603k · The exact positive word was already in the list

December 29 · Sindri · P0 I01 / I03 / R04 · preliminary.
[Plan](residual603i-results.md#next-diagnostic-603k) · [ARM report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/101#issuecomment-8199022606).
All four local x86 paired classes match the reported outcomes. These
are selected synthetic replays. No independent Pi wave equality claim.

| Seed and shift | Stock → 603h payload errors | Stock word 1 first / refined / final | Recovery | Best positive neighbor | Errors before recovery with neighbor |
|---|---|---|---|---|---:|
| 29120211 unmoved | 0 → 0 | 0 / 0 / 0 | no | none | — |
| 29120211 + | 20 → 20 | 9 / 0 / 20 | yes | +1 | 0 |
| 29120211 − | 13 → 13 | 22 / 24 / 13 | yes | −1 | 0 |
| 29120206 − | 24 → 0 | 16 / 24 / 24 | no | −1 | 0 |

The narrow prediction of recovery and an exact neighbor holds on both
211 shifts. Both stop at the same correct EOM position, 240 bits.
All other payload blocks were exact. The inference that recovery lacks
the correct word fails on the positive shift.

[Layer trace](layers603k.py) found the exact refined word sixth of
1,537 entries on positive 211. Five distinct words beat its score.
The winner led by 0.005981056 and already had 20 errors before local
expansion. Suppressing expansion cannot protect this word.

On negative 211 none of 7,997 distinct words was exact. The closest
ranked, one-flip and two-flip entries missed by 7, 10 and 9 bits.
A double flip moved the winning parent from 11 to 13 errors. Keep
coverage and ranking separate. No new receiver or submission.

## Reproduce

From the [603c environment](train603c-results.md#reproduce) run

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/wid0_integrity/transfer603k.py
python3 -B tests/wid0_integrity/layers603k.py
```

The [paired probe](transfer603k.py) checks the unchanged 603h against
the instrumented stock output. The run reused the existing matching
603c, 603h and 603e builds. Require exact integer counts and score
differences within 1e−8.

## Next diagnostic 603l

Compare the positive-score neighbor of word 1 with the native recovery
winner on both shifts of 114 and 211. Fit the two path gains on the
first half of each 20 ms interval and evaluate the second without
refitting, using the [603 split](recovery603-results.md). Require the
neighbor to win at all three timing offsets on all four observations
and tie on exact 107 positive. Any failure rejects this explanation.
Keep results out of selection. No claim of independence from the search.
