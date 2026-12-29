# 907 · Both single flips worsen a clean wrong return at a two-bit tie

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/aecd3f49b148b3448cc9efc4d2a200ffe6db1c20/SINDRI_STATUS.md)

**Breaking the tie alone would miss this case.** On the [906
challenge](cross906-results.md), 930 and 931 alone share the global
minimum, both +0.630396962. They are also the two wrong bits.
The frozen comparator abstains. On one common fit, the stock
two-error waveform is cheaper than either single-error waveform.
Moving from stock to truth requires changing both simultaneously.
This finding concerns the common score only. No joint receiver or
change to handling ties has been tested.

| Payload / disturbance | Flip 930 | Flip 931 | Flip both | Frozen test |
|---|---:|---:|---:|---|
| 9060101 / 9010104 | 95,476,366 | 2,080,245,541 | 24,511,014 | None |
| 9060101 intact | 123,149,235 | 1,830,428,495 | 72,872,334 | None |
| 9070101 / 9070101 | 62,196,059 | 682,062,106 | 1,122,763,360 | 101 |

Changes from truth in squared PCM units, delay 855 on both disturbed
inputs. Both controls were exact. All 1920 intact magnitudes tie at
50. The independent noisy control has a unique minimum of 3.837561.
Neither control challenges a two-way weak tie. All three native
returns agree between file and stream, end clean and remain unchanged.

## Reproduction

Use [904 setup](grid904-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/tie907.py "$B"
```

Require [driver](tie907.py) exit zero, positions and ties exact, soft
values within 0.000001, costs within one unit. Both fits rank 49,
40894/603 and 40845/652 training/scoring windows. Next compare the
three individual stock-to-rival fits on the same case, each with
its own exclusion mask. Retain controls and veto any exact loss.
