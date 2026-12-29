# 983 · Freezing alignment preserves the effect of neighboring errors

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/715e956142d9f489186f3fdad09e0d029fd9bafb/SINDRI_STATUS.md)

**Oracle diagnosis only.** Fit alignment once per recording
from the unchanged stock word at the [958](sample958-results.md)
windows. Hold it fixed for all context edits. Without reference
neighbors the score selects 3/11 correct pairs. Preceding six
alone give 5/11, following six alone 7/11 and both 11/11.
All original and both-sided choices match [981](local981-results.md)
and [982](neighbor982-results.md). Refitting alignment is unnecessary
for any observed reversal. Neither side alone suffices. In particular,
either unilateral edit damages the correct clock pair at 662.

| Input | First bit | Correct XOR | No edit | Preceding | Following | Both |
|---|---:|---:|---:|---:|---:|---:|
| Clock | 659 | 1 | 1 | 1 | 1 | 1 |
| Clock | 662 | 0 | 0 | 2 | 2 | 0 |
| Clock | 665 | 1 | 2 | 1 | 2 | 1 |
| Clock | 673 | 0 | 1 | 2 | 3 | 0 |
| Joint | 643 | 2 | 2 | 2 | 2 | 2 |
| Zero | 661 | 3 | 1 | 0 | 1 | 3 |
| Zero | 668 | 0 | 2 | 0 | 0 | 0 |
| Zero | 673 | 1 | 2 | 1 | 1 | 1 |
| Positive | 636 | 1 | 3 | 3 | 1 | 1 |
| Positive | 665 | 3 | 2 | 0 | 3 | 3 |
| Positive | 668 | 0 | 2 | 1 | 0 | 0 |

## Reproduction

Use [979 setup](split979-results.md#reproduction). Save the small
cost log outside Git for reuse.

```sh
FIXED=$(mktemp)
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/fixed983.py "$D" "$PAIRS" "$CLOCK" "$FACTORS" "$HELD" > "$FIXED"
```

[Driver](fixed983.py) prints input, index, correct mask, neighbor
widths and four excess costs in XOR order. Require unique minima
as shown and maximum endpoint error 0.042972 within 0.000002.
These selected cases use known neighboring bits. Next compare
coded disagreements without rendering new audio.
