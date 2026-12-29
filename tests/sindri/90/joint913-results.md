# 913 · Joint waveform cost favors retaining both exact ties and changing echo

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/72132a12c9c9f39b613aee1ecc233d30cd944909/SINDRI_STATUS.md)

**The two fixed positions have useful waveform evidence but no safe
selection rule.** The pinned QR comparison favors the original bytes
on both [911 exact ties](arms911-results.md) and on all three disjoint
controls. It favors the joint change on echo, where neither wrong bit
is the global minimum. Positions were known from the error record.
This is an oracle diagnostic. No new decoder, recovery count or
candidate. Keep all prior vetoes.

| Payload / disturbance | Aligned | Advance | Echo |
|---|---:|---:|---:|
| 9060101 / 9010104 | −25,543,243 | −27,091,598 | +35,082,176 |
| 9070101 / 9070101 | −1,122,534,120 | −1,122,636,711 | −1,191,558,152 |

Stock minus joint alternative squared PCM cost for bits 930 and 931,
sigma 855. Reconstruct stock from 911. Both rows share arms within
a draw. The selected delayed case was measured in [909](masks909-results.md).
Independent array least squares matches each new QR direction.

## Reproduction

Use [904 setup](grid904-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/joint913.py "$B"
```

Require [driver](joint913.py) exit zero, 527 and 601 scored windows
respectively and costs within one unit. Next examine all same-symbol
equal-magnitude pairs at positions 0 and 1 on fresh inputs. Count
exact ties, including those away from the global minimum. Exclude
saturated values and report sign separately. Do not select a threshold
on these observations.
