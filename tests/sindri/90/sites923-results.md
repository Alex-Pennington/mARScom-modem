# 923 · All six positive ties share mask 48 but four have a closer rival

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/094f051cc9005918a6984edd30de6ab0fc5942f1/SINDRI_STATUS.md)

All six [917](positive917-results.md) correct sites share the same
alternative for both leading bits. It reverses those bits only.
For four sites the nearest *overall* alternative instead changes
a different bit. Tied leading values alone identify neither a
wrong decision nor the nearest alternative to the received point.

| Seed | Starting bit | Winner | Shared alternative | Nearest overall |
|---|---:|---:|---:|---:|
| 9150101 | 102 | 52 | 4 | 60 |
| 9150101 | 186 | 16 | 32 | 17 |
| 9150101 | 552 | 16 | 32 | 17 |
| 9150102 | 150 | 16 | 32 | 17 |
| 9150102 | 474 | 52 | 4 | 4 |
| 9150102 | 1284 | 32 | 16 | 16 |

All labels after XOR scrambling. File and stream outputs, original
soft traces and observed sites agree. No new cases. Next compare
the four previously unscored nearest rivals with stock using the
same QR method. Any preferred rival vetoes the directional test.

## Reproduction

Use [889 setup](symbol889-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/sites923.py "$B" \
  "$C/workloads/marscom-modem/sindri-i23-global-arm64/observe.py"
```

Require [driver](sites923.py) exit zero and exact labels with
absolute soft error below 0.00001. No delivery changes.
