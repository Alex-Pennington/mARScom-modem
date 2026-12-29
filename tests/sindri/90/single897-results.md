# 897 · No single update explains both directions

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/9a4dc643861df05261c88fa4a4c605ae01ca33f6/SINDRI_STATUS.md)

**Reject single-flag sufficiency.** At 196, enabling adaptation
moves the original signed soft value from −4.634 to −0.149 but
leaves bit 1252 wrong. On the exact earlier reversal, disabling
that update changes +0.242 to −3.905 and creates the error.
Disabling 186 there also creates it. Both introduced errors were
clean. They are forced raw outcomes in this diagnostic and the
separate offline comparison corrected each. Keep all vetoes.

| Swapped index | Base signed soft | Earlier reversal signed soft |
|---|---:|---:|
| 152 | −4.634 | +0.211 |
| 158 | −4.567 | +0.387 |
| 166 | −4.733 | +0.505 |
| 186 | −4.014 | −0.107 |
| 196 | −0.149 | −3.905 |

Positive favors truth. The offline comparison corrected the
base error only on 186 and 196. All four single changes on
8850101 (190 and 195 in both directions) stayed exact at +50.
File and stream agree. This is the same [896 pair](flags896-results.md)
with exactly one differing pre-target adaptation choice in each
intervention. No independent decoder improvement.

## Reproduction

Use [889 setup](symbol889-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/single897.py "$B" \
  "$C/workloads/marscom-modem/sindri-i23-global-arm64/observe.py"
```

Require [driver](single897.py) exit zero, schedule readback, table
within 0.001 and outcomes exact. Next compare 186 and 196 together
versus the complementary three updates. The pair must reverse both
signs and the complementary set must preserve both to support
local sufficiency. This is an explanation test only.
