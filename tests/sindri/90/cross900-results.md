# 900 · Exact crossed controls do not exercise either warning pattern

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/fe70e76534d525a817abfab2bc3c1f7f8d54d61d/SINDRI_STATUS.md)

**Inconclusive for 00 and 10.** All 24 aligned inputs returned
clean exact 1920-bit payloads on both paths with no offline changes.
None had update 196 off. Thus no collision was possible at the
[899](distance899-results.md) location. Skipping 186 alone is
compatible with exact output on two distinct payloads.

| Payload / disturbance | Exact | 11 | 01 | 00 or 10 |
|---|---:|---:|---:|---:|
| Fresh / fresh | 8 | 8 | 0 | 0 |
| 7700114 / fresh | 8 | 8 | 0 | 0 |
| Fresh / 7700114 | 8 | 5 | 3 | 0 |

Use fresh seeds 9000101 through 9000104 in matched pairs,
then change only one side to 7700114. Each pair shares draws
across broad sigma 855 and 810. Only 9000102 at 855 and 9000104
at both levels produced 01. Four independent new seed pairs,
no rate estimate and no authority to select or change any bit.

## Reproduction

Use [889 setup](symbol889-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/cross900.py "$B" \
  "$C/workloads/marscom-modem/sindri-i23-global-arm64/observe.py"
```

Require [driver](cross900.py) exit zero and the exact table. Next
test the same lags at other symbols on disjoint controls. A single
clean exact symbol with the pattern refutes a deterministic warning.
