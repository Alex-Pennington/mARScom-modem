# 985 · Native soft metrics fix six bits and damage six with stock neighbors

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/e15519aa2786c3125ee5ddc4ace4d56308e8d9c1/SINDRI_STATUS.md)

**Reject direct substitution.** Score all four alternatives with
the native signed soft inputs over just the 16 differing or
potentially differing coded positions. All 44 minima are unique.
In stock context the best local word agrees with PCM on eight
of eleven pairs and is correct on only four. It would damage six
bits while correcting six. At 9680101 zero, bit 661, the native
score selects the correct double change that PCM missed. At 668
both methods damage a correct pair in different ways.

| Reference neighbors | PCM hit / miss | Truth hit / miss | Pair bits fixed / damaged |
|---|---|---|---|
| None | 8 / 3 | 4 / 7 | 6 / 6 |
| Preceding six | 9 / 2 | 6 / 5 | 6 / 3 |
| Following six | 8 / 3 | 4 / 7 | 6 / 6 |
| Both | 11 / 0 | 11 / 0 | 9 / 0 |

Only the first row uses available neighbors. Remaining rows are
oracle controls. No ties, no receiver change. This is a selected
set with repeated variants and overlapping context.

## Reproduction

Use [984 setup](parity984-results.md#reproduction) and run

```sh
python3 -B tests/sindri/90/soft985.py "$FIXED" "$PAIRS" "$CLOCK" "$FACTORS" "$HELD"
```

[Driver](soft985.py) verifies all local cost differences by full
prefix re-encoding and checks the 983 key set. Require exact counts.
Next test whether fitting the neighboring bits jointly captures
the reference-free local cost signal.
