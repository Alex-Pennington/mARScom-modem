# 942 · Neither delay nor clock alone accounts for the two list omissions

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/a449ac74107e6cbee12f0bf7f6c53fe1d2c82c89/SINDRI_STATUS.md)

**Reject a single-factor explanation.** A fixed 5.25-sample delay
changed both fresh noisy controls from exact to accepted wrong.
Clock error alone lost one of those two. The combination returned
9400102 to exact, yet pushed the correct word below 97 rivals on
9240101. On that seed clock alone also produced 13 emitted errors,
but the correct word was still uniquely second.

| Seed | Unshifted | Delay only | Clock only | Both |
|---|---|---|---|---|
| 9240101 | 2 / 2 | 2 / 2 | 13 / 2 | 13 / 98–101 |
| 9400101 | 0 / 1 | 12 / 83–85 | 0 / 1 | 8 / 24–26 |
| 9400102 | 0 / 1 | 6 / 2 | 22 / 54–56 | 0 / 1 |

Entries give stock bit errors / rank of truth including ties under
[941](count941-results.md). All twelve outputs report success and
EOM with 240 bytes. Eight new native checks matched instrumented
stdout and bit replay. Reuse baseline 9240101 from [924](fresh924-results.md)
and all joint observations from [940](native940-results.md).
Clock is −17.5 ppm. Noise precedes cubic interpolation. Delay alone
also moved each reported start from 0.505 to 0.506 s at printed
precision. This does not identify an internal timing change.

Same stock build, matched generated sources but different input
samples. These selected stress cases do not establish a change
between revisions or a field rate. Next separate integer shifting
from fractional interpolation on the two fresh exact baselines.

## Reproduction

Use [940 setup](native940-results.md#reproduction) and FRESH from
[924](fresh924-results.md#reproduction). From modem root run

```sh
FACTORS=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/factor942.py "$D" "$FRESH" "$CLOCK" "$FACTORS"
```

Require [driver](factor942.py) exit zero, exact table and acceptance
fields. The tuples end with best minus reference metric.
