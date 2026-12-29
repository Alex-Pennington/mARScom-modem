# 956 · The largest gap chooses two wrong words when every offered word is wrong

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/5041f69e24a06e67e916740c5112e7a510519207/SINDRI_STATUS.md)

**Reject highest-gap selection.** Seven of nine new pairings give
exact words. The two failures have no correct full prefix among the
four alternatives. On 9240101 clock versus joint both emitted
payloads have 13 errors. The selected word has 16. No ranking of
those four alternatives can recover the payload.

| Seed | Left / right | Input errors | Full prefix errors L / R / F / B | Winning arm / gap |
|---|---|---|---|---|
| 9240101 | Delay / clock | 2 / 13 | 5 / 14 / 0 / 14 | F / 264 |
| 9240101 | Delay / joint | 2 / 13 | 5 / 12 / 0 / 11 | F / 160 |
| 9240101 | Clock / joint | 13 / 13 | 14 / 12 / 16 / 16 | B / 126 |
| 9400101 | Delay / clock | 12 / 0 | 11 / 0 / 0 / 11 | R / 406 |
| 9400101 | Delay / joint | 12 / 8 | 11 / 8 / 9 / 3 | R / 126 |
| 9400101 | Clock / joint | 0 / 8 | 0 / 8 / 8 / 0 | B / 458 |
| 9400102 | Delay / clock | 6 / 22 | 6 / 22 / 35 / 0 | B / 176 |
| 9400102 | Delay / joint | 6 / 0 | 6 / 0 / 0 / 20 | R / 262 |
| 9400102 | Clock / joint | 22 / 0 | 22 / 0 / 0 / 20 | R / 262 |

L and R are left and right. F copies the [954](first954-results.md)
first exchange into L and B into R. All emitted inputs differed
within pairs. No tied maximum. Three exact gains versus both-wrong
inputs and no loss of the four exact inputs. Compared with left
alone five gains, with right alone five gains. All pairings reuse
three [955](gap955-results.md) seeds, so no independent validation,
field rate or delivered gain. Check whether the same failure arises
on pure timing shifts without clock drift.

## Reproduction

From [942 setup](factor942-results.md#reproduction) run

```sh
python3 -B tests/sindri/90/challenge956.py "$D" "$FACTORS" "$CLOCK"
```

Require [driver](challenge956.py) exit zero and exact table.
