# 949 · Two timing losses have different competing paths

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/2532d66f7f967276cd475ea117a0533a6d1f3dd8/SINDRI_STATUS.md)

**Reject one fixed pair as a general explanation.** On the
[942](factor942-results.md) noisy inputs bit 697 reverses with
the same two paths, even after the full payload. At bit 657 both
paths change. At step 1919 the base pair alone would still prefer
the correct value on delayed input by 328 units. Reoptimizing
both paths gives the wrong value an 88-unit advantage.

| Seed / bit | Step | Input | Own margin | Other pair on this input | Excess cost of other correct / wrong path |
|---|---:|---|---:|---:|---:|
| 9400101 / 657 | 691 | Base | 666 | −480 | 2462 / 1316 |
| 9400101 / 657 | 691 | Delay | −164 | −218 | 554 / 500 |
| 9400101 / 657 | 1919 | Base | 678 | 12 | 1858 / 1192 |
| 9400101 / 657 | 1919 | Delay | −88 | 328 | 318 / 734 |
| 9400102 / 697 | 731 and 1919 | Base | 50 | 50 | 0 / 0 |
| 9400102 / 697 | 731 and 1919 | Delay | −24 | −24 | 0 / 0 |

Use [948](release948-results.md) constrained minima, with correct
or wrong referring only to the specified bit. Margin is wrong
minus correct cost. At release the base pair itself flips for 657,
but the delayed pair favors wrong even on base. Between inputs the
two coded paths differ at 30 and 21 sites at release and 18 and 24
at step 1919 for 657, zero for 697. Native replay matches every
emitted payload bit. No new receiver trials or release change.

## Reproduction

Use the [942 setup](factor942-results.md#reproduction) and run

```sh
python3 -B tests/sindri/90/cross949.py "$D" "$FACTORS"
```

Require [driver](cross949.py) exit zero, exact table, nonnegative
excesses and exact coded distances. Next exchange only positions
distinguishing the competing paths at release.
