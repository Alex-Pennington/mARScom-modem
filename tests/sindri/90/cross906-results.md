# 906 · The fixed positions transfer but another symbol has two wrong bits

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/696bec7f21395e6b6d4b4442b1b5b6d1c5b443d4/SINDRI_STATUS.md)

**Keep the clean two-bit return open.** For payload 9060101 and
disturbance 9010104, both paths end clean with errors 930 and 931,
positions 0 and 1 of symbol 155. The frozen comparator abstains.
Neither wrong position belongs to the fixed [904 grid](grid904-results.md).
The two other new combinations stay exact. The same disturbance
therefore produces different wrong positions with different data.

| Payload | Disturbance | Flip 1079 | Flip 1157 | Flip both | Frozen test |
|---|---|---:|---:|---:|---|
| 9010104 | 9060101 | 61,590,871 | 53,477,617 | 109,831,714 | 184 |
| 9060101 | 9010104 | 123,698,912 | 40,085,907 | 163,521,507 | None |
| 9060101 | 9060101 | 89,361,630 | 43,735,029 | 136,181,378 | 262 |

Delay at sigma 855, squared PCM costs minus truth. All nine rivals
cost more, holding every other bit at truth. The actual two-error
decode is absent from this grid. No oracle repair, independent
rate, native ARM match or recommendation. Keep vetoes in place.

## Reproduction

Use [904 setup](grid904-results.md#reproduction). From modem root run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/cross906.py "$B"
```

Require [driver](cross906.py) exit zero, exact positions, choices and
rank 49 with 40679/818 and 40698/799 training/scoring windows.
Allow one squared PCM unit. Next locate the soft tie before testing
the four 930/931 explanations with a disjoint exact control.
