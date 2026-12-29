# 917 · All six fresh positive ties favor the exact waveform

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/c2cfa2bfc69d668b1f418adfe6cb1264d8438403/SINDRI_STATUS.md)

The pinned QR score and independent array fit prefer retaining both
correct bits on all six positive-positive ties from [915](ties915-results.md).
No comparable weak tie was exercised. The smallest magnitude here
is 19.149 against [0.630 on the delayed loss](tie907-results.md).
Keep the integrity veto. These are six positions in only two payloads.

| Seed | Starting bit | Scored windows | Stock minus joint alternative |
|---|---:|---:|---:|
| 9150101 | 102 | 592 | −67,811,475 |
| 9150101 | 186 | 601 | −78,708,427 |
| 9150101 | 552 | 580 | −75,825,300 |
| 9150102 | 150 | 552 | −97,247,545 |
| 9150102 | 474 | 489 | −66,422,689 |
| 9150102 | 1284 | 510 | −74,587,789 |

Each alternative flips the indicated bit and its successor. Costs
in squared PCM units. Position reconstruction used the original
aligned inputs because 915 retained aggregate tie counts. No new
panel. Next test whether the label map itself allows both bit
distances to use the same neighboring point.

## Reproduction

Use [877 setup](rank877-results.md#reproduction) with NumPy 2.3.5.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/positive917.py "$B"
```

Require [driver](positive917.py) exit zero, exact positions and window
counts, differences within one unit. No threshold or receiver change.
