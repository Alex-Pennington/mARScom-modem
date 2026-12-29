# 909 · Independent masks confirm the joint-only advantage on the selected tie

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/ba9b4a318d9eedfa8406ec07426aadf410a9e3ad/SINDRI_STATUS.md)

**All nine directions survive changing the mask.** From the
[907 stock output](tie907-results.md) the two single flips still
lose and only the joint change wins. Neither control prefers any
change. These are known alternatives on one selected tie and two
controls without a comparable tie. No general decision rule follows.

| Input | Flip 930 | Flip 931 | Flip both |
|---|---:|---:|---:|
| 9060101 / 9010104 delay | −2,055,851,115 | −71,036,981 | +24,468,065 |
| 9060101 intact | −123,149,235 | −1,830,428,495 | −72,872,334 |
| 9070101 / 9070101 delay | −62,405,975 | −682,039,043 | −1,123,428,675 |

Stock minus changed squared PCM cost from the pinned QR routine
with the delay at sigma 855. Each pair excludes only its own
different windows from the fit. The array least-squares calculation
agrees on all nine. Stock bytes reconstructed from 907, no new
decoder observations. Values in different columns use different
masks. Compare signs against zero within columns.

## Reproduction

Use [904 setup](grid904-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/masks909.py "$B"
```

Require [driver](masks909.py) exit zero, table within one unit and
score window counts 597/579/527, 588/597/527 and 537/611/601.
Next test whether the same pair tie persists under aligned,
advance and echo with the same draw. Keep the target fixed. No
selection changes or release, including on correct weak ties.
