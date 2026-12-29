# 944 · Fourier delay reproduces all eighteen errors without cubic interpolation

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/c58ea204bd2c1fca8c5150ec5f46e06b3ef75b4b/SINDRI_STATUS.md)

**Preliminary stock playback sensitivity.** A positive quarter
sample (5.21 microseconds) changes two previously exact noisy
payloads to accepted wrong on the [942 baseline](factor942-results.md).
A Fourier shift gives exactly the [943 cubic error positions](split943-results.md)
on both. This rules out a requirement for cubic interpolation.
On the negative shift the second input has nine different errors,
so reversing the shift is unsafe too.

| Noisy seed | +0.25 PCM digest prefix | Errors / common with cubic +0.25 | −0.25 PCM digest prefix | Errors / common with cubic +0.25 |
|---|---|---:|---|---:|
| 9400101 | 13017a72360ba81b | 12 / 12 | 83e00988076402cd | 0 / 0 |
| 9400102 | 14cc64f8c53f46f7 | 6 / 6 | 4b1f1427262467c9 | 9 / 0 |

The nine LSB-first decoder positions are 673, 675, 677, 680, 681,
683, 684, 686 and 687. All four shifted intact controls remain
exact. All eight return success, EOM, 240 bytes, 0.505–16.505 s.
No clipped samples. Zero-pad to 1594323 samples, phase shift on
the odd Fourier grid, then crop and round to signed 16-bit.
Before cropping and rounding, numerical inverse maximum error is
below 1e−7 PCM units. These selected inputs share a generator and
receiver. No revision comparison, field rate or mitigation claim.
Next test both directions on disjoint payloads.

## Reproduction

Use [943 setup](split943-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/fourier944.py "$D" "$FACTORS"
```

Require [driver](fourier944.py) exit zero and exact verdicts,
positions, counts and digest prefixes above.
