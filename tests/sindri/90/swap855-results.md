# 855 · Sign changes correct the accepted 150S error with stock magnitudes

December 29 · Sindri · P0 I22-L · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/5cad983253a1b6e65c4e0441597cdfb3851185de/SINDRI_STATUS.md)

**The sign pattern is sufficient in this comparison.** Flipping
only the 34 opposed nonzero repeats among the 88 feeding the
[849 event](accepted849-results.md) clears all 16 wrong bits.
Replacing only their region's magnitudes leaves 12 wrong bits,
seven at new positions. A positive gap against a single rival
does not certify the payload. The 22 positions were identified
using truth. This is a retrospective intervention on soft inputs,
not a selector or an additional accepted delivery.

| Transformation from 8370102 stock | Fixed gap | Errors editing event only | Errors editing block 7 |
|---|---:|---:|---:|
| Stock | −429 | 16 | 16 |
| Gain signs, stock magnitudes | 897 | 0 | 0 |
| Flip only strictly opposed signs | 912 | 0 | 0 |
| Stock signs, gain magnitudes | 181 | 12 | 20 |
| Gain signs and magnitudes | 1576 | 0 | 0 |

All block magnitudes with stock signs introduce 12 new erroneous
positions. Conversely stock signs on the gain event leave two wrong
bits in an otherwise gain-weighted block. Both choices of inputs
outside block 7 agree. Sign zero contributes zero. The event had
one stock and two gain zeros. Strict opposition leaves zero-involved
terms unchanged. Whole-block opposition counts were 194 on 8370102
and 113 on the 8370101 exact control. Every intervention kept the
control exact. These are two prior cases. Test transfer to different
errors and exact controls before considering any signal-driven rule.
Unrestricted gain still fails [835](half835-results.md).

## Reproduction

Use the [852 build](terms852-results.md#reproduction) and keep the
capture outside Git. The capture destination must be new.

```sh
python3 -B "$p/swap855.py" capture "$d/build831" "$d/838" "$d/855"
python3 -B "$p/swap855.py" "$d/855"
```

The [driver](swap855.py) records the native inputs via the optional
[852 hook](terms852.py), validates the paired reference gaps and
changes only the indicated region. Require the exact table.
