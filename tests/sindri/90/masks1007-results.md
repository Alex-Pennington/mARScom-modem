# 1007 · No combination of the selected edits can repair either rolling word

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/4739934372d3ae1f1e14d98ca6d32239da8438bb/SINDRI_STATUS.md)

**Preliminary.** Stop ranking combinations of these edits on
the two rolling words. Neither set includes the needed correction,
even with known answers. The terminal word of 10030102 is different.
A single one of its five masks turns it into the correct payload.

| Noisy input | Starting word | Masks / rank | Distinct words | Initial errors | Minimum errors | Minimizers |
|---|---|---|---:|---:|---:|---:|
| 10030101 | rolling | 20 / 20 | 1048576 | 25 | 17 | 1 |
| 10030101 | terminal | 20 / 20 | 1048576 | 25 | 12 | 1 |
| 10030102 | rolling | 5 / 5 | 32 | 14 | 14 | 2 |
| 10030102 | terminal | 5 / 5 | 32 | 26 | 0 | 1 |

Both intact controls have one exact word for each starting context,
with no edit. The terminal 10030102 witness is mask 2 in zero-based
lexicographic order. These are answer-derived error masks from
[1005](common1005-results.md). The counts describe combinations
of known positions on cached bit strings, not new receiver trials.
No payload change or gain claim.

## Reproduction

Use the [1006 cache and witness log](context1006-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/masks1007.py "$FRESH" "$LOG"
```

[Driver](masks1007.py) reduces masks under XOR, visits distinct
outputs in Gray order and independently applies selected original
masks by symmetric difference. Require the table, zero intact
errors and the printed correction indices. Next isolate waveform
ranking on the one terminal list known to contain truth.
