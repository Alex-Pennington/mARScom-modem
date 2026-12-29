# 1026 · A longer recording changes all three stock error counts

December 29 · Sindri · P0 I22-P · preliminary. All three selected
noisy 150S Playback payloads are exact with half feedback at both
lengths. Stock is exact on one of three without padding and none
with padding. The extra zeros move the reported endpoint earlier
in both builds. Half feedback leaves that dependence unresolved.

| Seed | Stock errors, original / extended | Half feedback, original / extended |
|---|---:|---:|
| 8080114 | 0 / 2 | 0 / 0 |
| 10030101 | 25 / 18 | 0 / 0 |
| 10030102 | 14 / 15 | 0 / 0 |

Both builds returned success, EOM and 240 bytes on each signal.
Intact controls stayed exact. Windows changed from 0.505–16.505 s
to 0.505–15.805 s. Original values come from [1025](half1025-results.md).
Six newly tested extended pairs have no lost exact, changed wrong or
new wrong. They reuse the three seeds and cannot establish a rate or
overturn the independent screen. No ARM or production change.

## Reproduce

After [903 setup](play903-results.md#reproduction) through the stock builds,
run `OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/tail1026.py "$D"`.
[Driver](tail1026.py) adds 288000 complex zeros after conversion.
Require table and exact paired timestamps. The measured run reused
the 1025 trial binary. The standalone command rebuilds it.

## Next falsification 1027

Stress the unchanged trial with the saved [968](held968-results.md)
counterexamples, 9680102 control then 9680101, zero, +0.25 and
−0.25 input sample. Reconstruct baseline bytes from cached metrics,
verify input digests and use only the trial receiver. Require every
exact retained, no new or changed wrong, same timestamps, mode, EOM
and length. Stop on first violation. No promotion on these selected
inputs. If safe, freeze an independent endpoint and timing crossover
before generating anything further.
