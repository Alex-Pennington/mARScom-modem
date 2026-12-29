# 904 · The delayed waveform favors truth over all three known alternatives

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/e95f8f160370b7fec3e43d8922f1c3d4a2a3352f/SINDRI_STATUS.md)

**Retain the rank conflict.** For the [902 miss](rank902-results.md)
the actual stock output has 29,518,711 more squared PCM error than
truth. Changing only the tested bit 1157 from stock makes the fit
worse by another 43,541,001. The frozen comparison retains stock.
The best waveform was outside that comparison. This test knows the
positions in advance and cannot establish safe receiver selection.

| Seed | Input | Flip 1079 | Flip 1157 | Flip both |
|---|---|---:|---:|---:|
| 9010104 | Intact | 72,861,056 | 72,828,160 | 145,689,317 |
| 9010104 | Delay 855 | 29,518,711 | 43,894,886 | 73,059,712 |
| 9020101 | Intact | 72,863,712 | 72,875,673 | 145,745,170 |
| 9020101 | Delay 855 | 60,763,057 | 100,770,744 | 163,605,321 |

Entries are costs minus truth for changes **from truth**. For each
input fit a single 49-tap response on windows common to all four
waveforms and score the remainder with that response. Both fits
have full rank. Training/scoring counts are 40679/818 and 40710/787.
The independent control's actual weakest bit is 547. The table
challenges the same two fixed positions, without claiming rank
transfer. Keep [deep fade](paired772-results.md) and [noise](noise774-results.md)
vetoes. No delivery changes.

## Reproduction

Use [877 setup](rank877-results.md#reproduction) with Python 3.12
and NumPy 2.3.5. Run the [driver](grid904.py) from modem root.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/grid904.py "$B"
```

Require exact counts and costs within one squared PCM unit. Next
check the same four explanations with new payload and noise draws
crossed separately against 9010104. A single incorrect minimum
rejects transfer. No estimator tuning or release.
