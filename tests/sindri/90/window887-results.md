# 887 · Ten milliseconds of noise suffice for a clean wrong at 47 dB

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/f14b2ecbf6c784d6797d359dbe9f31b5d737adfd/SINDRI_STATUS.md)

**Local noise suffices, but removing it is not the only way to
clear the error.** With only the center window noisy, stock still
marked a 240-byte payload with one wrong bit clean at EOM 1920, despite a reported
first-block SNR of 47.00 dB. The comparison corrected this isolated
error. Removing noise 20 ms earlier also cleared the original error,
with no change to the noisy center. Removing it later left the wrong
delivery in both alternatives. Keep the integrity finding open.

| 7700114 window | Treatment | Block 1 dB | Rank of 1252 | Wrong bits before / after |
|---|---|---:|---:|---|
| Earlier | Remove | 25.54 | 1 | 0 / 0 |
| Earlier | Retain only | 49.07 | 1253 (index order) | 0 / 0 |
| Center | Remove | 25.42 | 431 | 0 / 0 |
| Center | Retain only | 47.00 | 1 | 1 / 0 |
| Later | Remove | 29.69 | 4 | 1 / 1 |
| Later | Retain only | 27.17 | 419 | 0 / 0 |

All six [885](cross885-results.md) control-seed 8850101 variants
were exact. Both paths agreed and all outputs were clean. Removing
or retaining noise means swapping the actual post-clipping samples
with their intact counterparts. The center window contains over
99.99999% of the energy of the TX difference from flipping bit 1252.
The shifted windows are controls of equal duration, not equal energy.
Local synthetic diagnosis only. The truth-based location cannot
be used for release. No new decoder or ARM measurement.

## Reproduction

Use [877 setup](rank877-results.md#reproduction) with NumPy 2.3.5.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/window887.py "$B"
```

Require [driver](window887.py) centers 21897 and 21900 at 48 kHz,
480-sample windows at offsets −960, 0 and 960, the table within
0.01 dB and exact controls. Next reverse just the earlier disturbance
while retaining its energy. Check for a sign change at the target
with unchanged synchronization and no new control errors.
