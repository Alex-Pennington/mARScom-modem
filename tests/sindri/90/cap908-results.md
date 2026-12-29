# 908 · The demapper cap alone does not reproduce the playback loss

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/9d655e9bc27975ff4ec19d3fa16d9199444c870f/SINDRI_BACKLOG.md)

**Reject sufficiency of this first cap.** All four outputs remain
exact with success, EOM, 240 bytes and identical reported fields
within each pair. [905](estimate905-results.md) changed two bits
by increasing the estimate on this same noisy input. Reducing
only the first cap while retaining the lower estimate does not.

| Input | Fixed estimate dB | Cap | Changed of 18,460 | Wrong bits |
|---|---:|---:|---:|---:|
| Noise | 7.382826 | 127 | 0 | 0 |
| Noise | 7.382826 | 96 | 16,562 | 0 |
| Intact | 8.154928 | 127 | 0 | 0 |
| Intact | 8.154928 | 89 | 17,336 | 0 |

On the 36959-symbol window limit the absolute integer demapper
output to floor(127 × 10^((low − high)/10)) using each input's
[measured estimates](estimate905-results.md). Values below the
limit remain untouched. This maps the high-gain saturation point
to low-gain units. It does not reproduce fractional precision or the
[second saturation after summing four repeats](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/src/modem/m110a_codec.h#L962-L990).
Neither mechanism is cleared. No cap change recommended.

## Reproduction

Use [903 setup](play903-results.md#reproduction) through the build.
From modem root run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/cap908.py "$D"
```

Require [driver](cap908.py) exit zero, exact counts and estimates
within 0.00001 dB. The observer builds from temporary copies. Next
keep these same first caps and apply matching limits to the repeat
sums, separately checking the second limit alone. Require exactly
the original two errors on noise and no change on intact before
attributing the loss to either intervention.
