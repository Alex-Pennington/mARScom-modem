# 955 · A wrong word with 32 errors outranks an exact word by gap

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/933355159a69e1e417f5df9fb52f24fd97ce5bc5/SINDRI_STATUS.md)

**Reject monotone confidence in the path gap.** For 9400102
clock, a forward exchange with 32 emitted errors has a gap of
142 versus 50 for the exact base. Even the winning full prefix
has 35 errors. The reverse exchange has the largest gap at 160.
It emits three errors but ends with the correct best prefix.

| Seed | Transform | Gaps B / T / F / R | Emitted errors B / T / F / R | Full prefix errors B / T / F / R |
|---|---|---|---|---|
| 9240101 | Clock | 98 / 28 / 258 / 10 | 2 / 13 / 0 / 13 | 5 / 14 / 0 / 14 |
| 9240101 | Joint | 98 / 70 / 158 / 18 | 2 / 13 / 6 / 17 | 5 / 12 / 0 / 11 |
| 9400101 | Joint | 448 / 126 / 86 / 474 | 0 / 8 / 8 / 0 | 0 / 8 / 8 / 0 |
| 9400102 | Clock | 50 / 48 / 142 / 160 | 0 / 22 / 32 / 3 | 0 / 22 / 35 / 0 |
| 9400101 | Delay | 448 / 26 / 88 / 312 | 0 / 12 / 11 / 0 | 0 / 11 / 11 / 0 |
| 9400102 | Delay | 50 / 24 / 30 / 50 | 0 / 6 / 8 / 0 | 0 / 6 / 8 / 0 |

B and T are the base and transformed inputs, F and R the
[954](first954-results.md) forward and reverse mixtures. Only
pairs with different emitted bytes enter. Gap is second cost minus
minimum over 1920-bit prefixes. Native emitted error counts match.
Larger gaps favor exact emissions in 16 of 18 mixed-quality
comparisons and exact full prefixes in 21 of 22. These comparisons
are dependent. The 258-gap recovery is the largest gap of its four
rows. All six groups have an exact top-gap full prefix, including
both winners of the tie. Challenge this narrower post hoc observation
on unused pairings. No receiver change or safety claim.

## Reproduction

Use the [942 inputs](factor942-results.md#reproduction) and run

```sh
python3 -B tests/sindri/90/gap955.py "$D" "$FACTORS" "$CLOCK" "$FRESH"
```

Require [driver](gap955.py) exit zero and exact table.
