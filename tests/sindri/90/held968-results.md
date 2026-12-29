# 968 · A clear PCM winner is wrong twice when the list omits truth

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/7243bed690c3991eb8455c6248582a48045c99b7/SINDRI_STATUS.md)

**Reject the frozen three-word rule. Preliminary offline test.**
Two disjoint seeds produced six correlated timing observations.
Stock delivered all with EOM, three exact. Matched scoring selected
four exact, one wrong-to-exact, no exact losses and two wrong-to-wrong.
There were no cutoff ties, timing failures or unresolved scores.
The positive shift increases the error count from 30 to 31.
Both wrong lists omit truth. A positive winning margin cannot
certify correctness. No receiver, acceptance or policy change.

| Seed | Index | PCM digest prefix | Stock errors | Errors by rank | Pick | PCM margin |
|---|---:|---|---:|---|---:|---:|
| 9680101 | 0 | 5f7ee5f548762ab9 | 29 | 32,31,28 | 3 | 4086348829 |
| 9680101 | 1 | 4a586aad5f2415e0 | 30 | 32,28,31 | 3 | 3661562796 |
| 9680101 | 2 | b9d5ff01d4f15b3e | 8 | 6,0,12 | 2 | 13914945389 |
| 9680102 | 0 | c9588523ce4f45cb | 0 | 0,3,3 | 1 | 12108449853 |
| 9680102 | 1 | 2202c40e34b2bd8a | 0 | 0,3,3 | 1 | 12016152870 |
| 9680102 | 2 | 61ba3e9361e5c9f8 | 0 | 0,3,9 | 1 | 12013682949 |

## Reproduction

Use [967 setup](three967-results.md#reproduction) for the pinned
build directory. No prior captures required for these six inputs.

```sh
HELD=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/held968.py "$D" "$HELD"
```

[Driver](held968.py) verifies stock and trace parity, then applies
967 to zero, positive and negative quarter-sample delays in that
order. Require the table within one margin unit and maximum timing
error 0.001950 within 0.000002 sample. Use saved soft inputs for
the rank check. No retraining or repeat of this panel.
