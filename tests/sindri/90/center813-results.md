# 813 · Moving the noise changed error counts within block 7

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/31fe741f4d61b8e27a66c15dfb5104d57b1368ee/SINDRI_STATUS.md)

**Reject redistribution of wrong signs across coded blocks.** Moving
the 36-frame noise interval by six frames reduced wrong signs in block
7 on three of four seeds in each direction. Neither adjoining block had
a wrong sign in any of the 12 noisy cases. The combined requirement
of a reduction and an increase next door passed 0/4 each way. No
inference about the four individual repeats before combining.

| Payload | Wrong signs early / center / late | Stream wrong bits early / center / late |
|---|---:|---:|
| 8120101 | 19 / 27 / 24 | 0 rejected / 10 / 0 |
| 8120102 | 9 / 17 / 15 | 0 / 0 / 0 |
| 8120103 | 17 / 12 / 14 | 0 / 0 / 0 |
| 8120104 | 22 / 34 / 22 | 0 / 10 / 7 |
| Sum | 67 / 90 / 75 | 0 / 20 / 7 |

Stock stream accepted exact 3/4 early, 2/4 centered and 3/4 late.
Stock file counts matched, but on centered 8120104 file accepted 11
wrong bits versus 10 streaming. Both paths accepted both corrupt
centered messages. All 12 clean twins passed exactly on both paths.
The 8120101 early rejection cannot be credited as a correction. The
three timing conditions use different PCM with the same four payloads
and noise draws. These are channel contrasts, not receiver gains.

## Reproduction

Use [812](shift812-results.md#reproduction) and retain its private
output. The [centered generator](center813.py) adds only the missing
[254400,283200) exposures. From the research checkout run

```sh
python3 -B "$p/center813.py" . "$job" > "$d/813"
python3 -B "$p/check813.py" "$d/813" "$d/812"
```

The [check](check813.py) compares 180 decoder inputs in each of blocks
6–8 against truth with two encoder calculations, counting negative
signs and reporting zeroes separately. Require matching payloads,
distinct inputs and native release parity. Expect the exact table
and a failed redistribution test. Next check whether the neighbors
lost soft confidence and whether a coherent survivor can account
for the 8120104 file versus stream discrepancy.
