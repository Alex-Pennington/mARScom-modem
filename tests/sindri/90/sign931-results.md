# 931 · The same signed contribution predicts opposite erasure outcomes

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/9b691620a36dc1c4fec712ab5e0ed3716933ef07/SINDRI_STATUS.md)

**Reject both sign classes.** The very same contribution of +212
units occurs at two [930](erase930-results.md) sites. Removing 45
in 9240101 adds three wrong bits. Removing 72 in the short 8080114
cut restores exact bytes. Even sign and magnitude together fail
to distinguish these interventions.

| Original value supports | Exact | Partial | Same errors | Added errors |
|---|---:|---:|---:|---:|
| Emitted | 2 | 0 | 1 | 3 |
| Terminal | 1 | 1 | 13 | 1 |

Positive means higher cost for the terminal code path. Summing
terminal minus emitted branch costs gives −392 on 9240101 and
−1206 on short 8080114. Terminal wins in both but is wrong on
9240101. These are counterexamples on two selected inputs. No
selection, threshold or new receiver run. Next compare the actual
waveform residuals of the distinct emitted alternatives before
considering any further work on ranking.

## Reproduction

Use [929 setup](support929-results.md#reproduction). Run from modem root

```sh
python3 -B tests/sindri/90/sign931.py "$FRESH" "$SHORT"
```

Require [analysis](sign931.py) exit zero and exact costs and counts.
All 22 indices must match the fixed 930 table.
