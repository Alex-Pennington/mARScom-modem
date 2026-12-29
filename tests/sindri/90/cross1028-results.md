# 1028 · Both builds reached the ceiling in the fresh timing crossover

December 29 · Sindri · P0 I22-P · preliminary. **Inconclusive.**
The [frozen test](timing1027-results.md#frozen-timing-and-tail-crossover-1028)
found no independent repair. End this half-feedback screen without
adding seeds or changing the threshold. No Pi submission.

| Input | Pairs | Stock exact | Trial exact | Paired gains / losses |
|---|---:|---:|---:|---:|
| Noisy quarter-sample shifts without padding | 4 | 4 | 4 | 0 / 0 |
| Same shifts with three seconds of trailing zeros | 4 | 4 | 4 | 0 / 0 |
| Padded intact and matched power dip | 4 | 4 | 4 | 0 / 0 |

No changed wrong, new wrong, missing delivery or paired endpoint
difference. Two padded Gaussian nulls gave zero messages on both
builds. Every signal returned success, EOM and 240 bytes with start
0.505 s. End time was 16.505 s without padding and 15.805 s with
padding, including all four same-signal comparisons. The timestamps
therefore still depend on available trailing samples. Two independent
seeds, correlated conditions. No field-rate or Live conclusion.

## Reproduce

After [903 stock builds](play903-results.md#reproduction) from modem root run

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/test_cross1028.py
python3 -B tests/sindri/90/cross1028.py "$D"
```

Require four tests and 12 retain, two empty and INCONCLUSIVE.
[Driver](cross1028.py) rebuilds the trial in scratch. The measured
run reused the 1025 trial. Positive and negative quarter-sample
delays use the [957](quarter957.py) transform before I/Q conversion.
Each padded noisy observation shares the full unpadded I/Q prefix.
[1025](half1025-results.md) stays a separate inconclusive result.

## Next diagnostic 1029

Use only saved [1023](feedback1023-results.md) histories. At summed
coded positions 1416 and 1417, exchange stock and half-feedback
values together, keeping the other 4678 positions fixed in each
direction. Compare rolling and terminal errors on both noisy and
both intact records. Are those two sign reversals necessary or
sufficient for exact recovery on 10030102? No new seeds or delivery
test. Require exact reconstruction of both 1024 anchors first.
