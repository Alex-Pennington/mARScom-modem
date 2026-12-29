# 948 · One wrong bit persists and the other reverses after release

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/cd458aef72666f5720524ac6e9ffb7f962cf72b4/SINDRI_STATUS.md)

**Reject longer traceback as a common cure.** In the synthetic
[947](classes947-results.md) magnitude exchange, bit 643 stays
wrong by two cost units. Bit 645 changes from wrong by 72 to
correct by 72. Both original inputs favor the correct value at
these particular positions, including the delayed inputs with
errors elsewhere. The hybrid creates a different failure.

| Seed and bit | Input | Margin at release | Margin at 1919 | Release components | Final components |
|---|---|---:|---:|---|---|
| 9400101 · 643 | Base | 638 | 638 | 198, 440, 0 | Same |
| | Delay | 164 | 164 | 74, 238, −148 | Same |
| | Magnitude | −2 | −2 | 30, −32, 0 | Same |
| 9400102 · 645 | Base | 124 | 124 | 12, 232, −120 | Same |
| | Delay | 104 | 104 | 16, 208, −120 | Same |
| | Magnitude | −72 | 72 | −104, 152, −120 | −16, 208, −120 |

Constrain the indicated bit to each value separately, minimizing
over all remaining decisions through the stated step. Margin is
wrong minus correct cost. Negative favors error. Release is at
step 677 or 679, 34 after the target. Re-encode both paths and
sum differences in three groups defined by the original pair.
They cover opposite signs in block 7, same-sign changes there and all
remaining coordinates. Each row uses its own optimal rivals.
Equal sums need not imply identical histories. All twelve minima
match the independent reversed-state calculation and each decision
matches unrestricted replay. No EOM or receiver change.

## Reproduction

Use [942 captures](factor942-results.md#reproduction) with Python
3.12.16 and NumPy 2.3.5. From modem root run

```sh
python3 -B tests/sindri/90/release948.py "$FACTORS"
```

Require [driver](release948.py) exit zero and exact table. Next
return to the actual delayed decisions at 657 and 697. Check
whether the margins of the competing paths change because of a
different rival or different weighting of the same rival.
