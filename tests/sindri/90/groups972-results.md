# 972 · No combination of the three site classes recovers the payload

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/ec67f4e653aa7076e2646d8c904acb77a8d667a3/SINDRI_STATUS.md)

**Reject.** On 9680101 no subset of the three classes gives
an exact emission or best full prefix. All 16 control arms remain
exact on 9680102. The 123-site forward exchange matches the
negative-delay error counts. Reverse gives 31 early errors versus
29 on the zero input despite restoring the same interval. Check
context before inferring that a whole-window exchange reproduces
the other receiver output.

| Mask | Forward sites | Forward early / full errors | Reverse early / full errors |
|---|---:|---|---|
| 0 | 0 | 29 / 32 | 8 / 6 |
| 1 | 23 | 20 / 18 | 34 / 35 |
| 2 | 98 | 38 / 35 | 18 / 18 |
| 3 | 121 | 8 / 6 | 31 / 32 |
| 4 | 2 | 31 / 32 | 8 / 6 |
| 5 | 25 | 18 / 18 | 36 / 35 |
| 6 | 100 | 36 / 35 | 19 / 18 |
| 7 | 123 | 8 / 6 | 31 / 32 |

Mask bits 1, 2 and 4 copy flips, magnitude changes and sites with
one zero respectively on [1264,1412). Forward copies negative
delay into zero, reverse the opposite. No reference bits select
sites. This interval was localized from known failures. One target
and one control, no independent trials or release change.

## Reproduction

Use [968 inputs](held968-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/groups972.py "$D" "$HELD"
```

[Driver](groups972.py) checks all 32 rolling outputs against native
Viterbi and full costs against independent dynamic programming.
Require exact table and zero errors on controls. Next compare
actual differing bits with left and right context restored separately.
