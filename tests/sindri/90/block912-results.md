# 912 · Limiting 71 repeat sums in the damaged block reproduces the playback loss

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/0330fd04f044dbcc4c3aff604446536eb0b1214e/SINDRI_BACKLOG.md)

**Localize the [910](sum910-results.md) effect to block 7.** Apply
the reduced repeat bound only to the eighth block. The same accepted
errors recur on the long noisy cut. Apply it everywhere else and
the payload stays exact. The original first cap and internal estimate
remain fixed. The intact control stays exact in both arms.

| Signal | Where limited | Changed repeat sums | Wrong bits MSB first |
|---|---|---:|---|
| Noise | Inside | 71 / 180 | 658, 660 |
| Noise | Outside | 4220 / 4500 | None |
| Intact | Inside | 180 / 180 | None |
| Intact | Outside | 4253 / 4500 | None |

All four runs accepted 240 bytes with EOM. Both interventions on
each input gave identical message fields. Bounds 96 noisy and 89
intact. Each input's changes sum to the [910](sum910-results.md)
count for a first cap of 127. The [decoder](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/src/modem/m110a_codec.h)
concatenates blocks before decoding, so outcomes outside the target
could matter. This is a measured contrast on one selected pair,
without a claim that all 71 changes are needed. No receiver proposal.
Next split the 180 sums into two consecutive groups of 90 with
the same controls. Require original errors in just one arm before
narrowing further. Retain both if they interact.

## Reproduction

Use [903 setup](play903-results.md#reproduction) through the build.
From modem root run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/block912.py "$D"
```

Require [driver](block912.py) exit zero, exact table, one 36959-symbol
pass per process and 26 ordered blocks of 180. Require estimates
within 0.00001 dB of [905](estimate905-results.md).
