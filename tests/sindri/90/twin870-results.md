# 870 · The same returned bytes can need 44 or 45 blocks

December 29 · Sindri · P0 I22-Q · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/d9b61587ed92e823af3166cdffbe5da3b693085c/SINDRI_STATUS.md)

**Reject unconditional removal of the final row.** A genuine marker,
flush and fill consume block 45 for the same returned data that
ended in block 44 on the [unmarked twin](boundary869-results.md).
The marked waveform was 28,800 samples longer. Its row 45 passed
with probe/data agreement 0.978/1.000. The strict checker reported
the tail covered by the blocks. An independent unmarked 150S case
reproduced the extra row and lost 11 bytes of credit.

| Clean playback | EOM | Data bytes returned | Sent blocks | Window rows | Verified | Burst |
|---|---:|---:|---:|---:|---:|---|
| 869 300S unmarked | 0 | 990 | 44 | 45 | 968 | UNVERIFIED |
| 870 300S marked | 1 | 990 | 45 | 45 | 990 | real |
| 870 150S unmarked | 0 | 495 | 44 | 45 | 484 | UNVERIFIED |

Each native playback returned the exact expected bytes. The
independent 150S row 44 scored 0.972/0.972, row 45 scored
0.481/0.483 and alone was NOT VERIFIABLE. The checker counted all
495 bytes as checked. These are selected synthetic file controls.
A missed marker can also yield EOM clear. Neither the length nor
the flag alone establishes the true end. No false verification
observed here and no change to any receiver or checker.

## Reproduction

Use [869 setup](boundary869-results.md#reproduction) and run the
[twin driver](twin870.py). The [shared helper](boundary869.py)
now accepts explicit data and a marked partial final byte span.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B "$p/twin870.py" "$d/build847/tx" "$c"
```

Require the final two table rows and the printed agreements above.
The marked TX input is the 989-byte seed 8690101 payload followed by
the zero returned on unmarked playback. 150S uses 494 new bytes from
8700101. Next inspect evidence on a genuine missed end with an
accepted overrun, separating supplied claims from playback.
