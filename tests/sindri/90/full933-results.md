# 933 · Full-record fitting retains the true minimum on both selected inputs

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/9d56f59e81b41fe857188f3d145f9e6000ed9e95/SINDRI_STATUS.md)

**Preliminary.** Removing the injected noise boundaries preserves
all four [932](wave932-results.md) winners. The same five-bit
alternative remains the closest wrong rival on noisy 9240101.
The single gain fit uses all 792240 signed 16-bit samples, including
intact regions. The conditional 600 ms tile test did not trigger.

| Seed | Signal | Stock minus truth | A minus truth | B minus truth |
|---|---|---:|---:|---:|
| 9240101 | Intact | 156664524826 | 281754151264 | 187956603954 |
| 9240101 | Noise | 12196782720 | 21095470290 | 10967594638 |
| 8080114 | Intact | 187958354734 | 156664924192 | 312984840826 |
| 8080114 | Noise | 14282567813 | 15596107799 | 21342345826 |

Values are differences in summed squared PCM error for the same
fixed templates as 932. Changing the gain fit and scored interval
changes the scale. No confidence or field rate follows. The receiver
does not supply truth, perfect sample alignment or a matched channel.
Next check whether the emitted and final paths even include the
correct bytes on disjoint pairs. No payload selection or release.

## Reproduction

Use [932 setup](wave932-results.md#reproduction). Run from modem root

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/full933.py "$D"
```

Require [driver](full933.py) exit zero, four unique winners at
index zero, both PCM pins and each difference within one unit.
