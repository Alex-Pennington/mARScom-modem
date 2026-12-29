# 947 · Changing reliability alone corrupts both exact payloads

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/f2f6cfff50d66dfbc4d23e8d811c3fdc089f7447/SINDRI_STATUS.md)

**Reject a sign-only explanation.** Replacing just the magnitude
of each block 7 value in the exact replay with its delayed magnitude,
while keeping every sign, creates seven and ten wrong bits. These
differ from the original 12 and six errors. Neither intervention
below transfers the original loss and also restores the exact
payload in reverse on both pairs.

| Seed | Changed coordinates with opposite signs | Same sign | To or from zero |
|---|---:|---:|---:|
| 9400101 | 29 | 128 | 0 |
| 9400102 | 10 | 126 | 0 |

First exchange entire values grouped by sign agreement. An opposite
sign can also have a different magnitude. Then split every nonzero
value into sign and magnitude and exchange one component at a time.
Forward moves from the delayed input into the base, reverse restores
the corresponding base information to the delayed input.

| Intervention | 9400101 forward / reverse errors | 9400102 forward / reverse errors |
|---|---:|---:|
| Opposite-sign coordinates | 9 / 0 | 6 / 3 |
| Same-sign coordinates | 0 / 9 | 3 / 6 |
| Signs only | 8 / 7 | 0 / 10 |
| Magnitudes only | 7 / 8 | 10 / 0 |

Zero transitions are absent. The two occupied groups together
are exactly the [946 full block](swap946-results.md). On 9400102
the six transferred errors match the original set but the reverse
introduces errors at bits 647, 649 and 654. The magnitude-only
forward errors start at 643 and 645, earlier than the first delayed
errors at 657 and 697. This tests interactions inside the decoder
on two selected pairs. It neither identifies a front-end cause nor
checks EOM admission. No proposed repair.

## Reproduction

Use [946 setup](swap946-results.md#reproduction) and run

```sh
python3 -B tests/sindri/90/classes947.py "$D" "$FACTORS"
```

Require [driver](classes947.py) exit zero and exact tables.
Trace the two earliest magnitude-only failures at release before
testing any further weighting rule.
