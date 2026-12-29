# 957 · A correct alternative loses twice to a fifteen-error word

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/811908bf17057b623e229664a30b7f97874c767f/SINDRI_STATUS.md)

**Reject the gap rule even when truth is available.** On both
9450102 comparisons against negative delay, the reverse mixture
has an exact full prefix. Yet the [956](challenge956-results.md)
rule selects the negative-delay prefix with 15 errors. The other
9450102 comparison keeps identical emissions with 11 wrong bits.
No exact input was lost. Only 9400102 positive versus negative
converts two wrong words to exact.

| Seed | Pair | Shared emitted errors | Offered full prefix errors L / R / F / B | Result errors |
|---|---|---:|---|---:|
| 9400101 | 0,+ | 0 | 0 / 11 / 11 / 0 | 0 |
| 9400101 | +,− | 0 | 11 / 0 / 0 / 11 | 0 |
| 9400102 | 0,+ | 0 | 0 / 6 / 8 / 0 | 0 |
| 9400102 | 0,− | 0 | 0 / 9 / 9 / 0 | 0 |
| 9400102 | +,− | 0 | 6 / 9 / 9 / 0 | 0 |
| 9450102 | 0,− and +,− | 5 | 13 / 15 / 20 / 0 | 15 |

Five unchanged pairs bypass ranking. These are 9400101 zero versus
negative, all three 9450101 pairs and 9450102 zero versus positive.
Only the last is wrong. The sole maximum tie on 9400102 zero versus
positive agrees on the exact word. Four source seeds, twelve dependent
comparisons. This is offline list diagnosis, with no receiver changes.

## Reproduction

Use [942 setup](factor942-results.md#reproduction). Reuse both
unshifted 940 captures. Observe only ten missing decoder inputs.
Check all twelve prior PCM digest prefixes and exact error positions
from [944](fourier944-results.md) and [945](hold945-results.md).

```sh
QUARTER=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/quarter957.py "$D" "$FACTORS" "$QUARTER"
```

Require [driver](quarter957.py) exit zero, twelve matches and exact
table. Keep temporary data outside Git. Next score available words
on the two actual timing inputs separately.
