# 943 · A quarter-sample shift reproduces all eighteen wrong bits

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/7b2c6423ea51557b9ddd3b883c928b28cda7e71c/SINDRI_STATUS.md)

**Preliminary.** On both noisy [942](factor942-results.md) inputs
the cubic quarter-sample arm reproduces every error of the 5.25-sample
arm and adds none. Whole-sample shifts alone remain exact, even where
the reported start time changes. These are the same two selected
seeds. No inference about other timing offsets or causes of failure.

| Shift | Reported start (s) | 9400101 noisy errors | 9400102 noisy errors | Intact errors on both |
|---|---:|---:|---:|---:|
| 5 samples at 48 kHz | 0.506 | 0 | 0 | 0 |
| 0.25 sample at 48 kHz | 0.505 | 12 | 6 | 0 |
| 10 complex samples at 96 kHz | 0.506 | 0 | 0 | 0 |

All twelve stock calls return success, EOM and 240 bytes, ending at
16.505 s. Wrong positions in decoder order, zero-based LSB first

- 9400101 — 657, 658, 660, 661, 666, 669, 670, 672, 673, 678, 680, 682
- 9400102 — 697, 698, 701, 702, 703, 706

The integer PCM shift replaces five trailing zeros with five leading
zeros, exactly reversible. The I/Q arm prepends ten complex zeros,
discards ten trailing values and leaves retained samples unrotated.
This also changes carrier phase relative to window start. The fractional
arm uses [940](native940-results.md) interpolation and rounding.
This leaves interpolation response and timing confounded. Next use an
independent spectral shift on the same inputs.

## Reproduction

Use [942 setup](factor942-results.md#reproduction). Run from modem root

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/split943.py "$D" "$FACTORS"
```

Require [driver](split943.py) exit zero and exact table, verdicts
and positions. The last two counts are errors and overlap with 942.
