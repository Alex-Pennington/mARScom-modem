# 965 · Full decoding changes an agreed error but still omits the correct word

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/93c1976ea8ca02e944670236f067293840f663b6/SINDRI_STATUS.md)

**Preliminary.** Both 9450102 zero and positive quarter-sample
inputs emit the same 11 bad bits. Both best full prefixes agree
on a different word with 13 bad bits. Neither contains truth and
both runner-up gaps equal 106. Ranking these two distinct words
cannot recover the payload. Do not release on agreement.

| Seed | Pair | Distinct words including emission | Full gaps | Wrong bits early / full left / full right |
|---|---|---:|---|---|
| 9400101 | zero, negative | 1 | 448, 380 | 0 / 0 / 0 |
| 9450101 | zero, positive | 1 | 232, 244 | 0 / 0 / 0 |
| 9450101 | zero, negative | 1 | 232, 58 | 0 / 0 / 0 |
| 9450101 | positive, negative | 1 | 244, 58 | 0 / 0 / 0 |
| 9450102 | zero, positive | 2 | 106, 106 | 11 / 13 / 13 |

Four exact agreements stay exact. Five dependent pairs, three
source seeds, no new channel trials. The first question is whether
a bounded list can include the exact prefix at all.

## Reproduction

Use [957 setup](quarter957-results.md#reproduction) and reuse
the pinned inputs. Run

```sh
python3 -B tests/sindri/90/agree965.py "$QUARTER"
```

Require [driver](agree965.py) exit zero, exact table and identical
full error positions on 9450102 at 640, 642–647, 649–651, 653,
655 and 656 in packed bit order. Next count all lower and equal
cost prefixes without imposing an end state.
