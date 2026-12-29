# 981 · The correct pair is always available but matched PCM selects it only three times

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/3150b33ca7df710fa255050fe7672348fc1286c3/SINDRI_STATUS.md)

**Reject local scoring.** On the 11 [979](split979-results.md)
triggers, render all four bit pairs with surrounding emitted bits
unchanged. The matched PCM residual has a unique minimum each
time, correct on only 3/11. Five bit errors disappear and six
new ones appear. Seven exact controls and two untriggered wrong
inputs stay unchanged. No wrong input becomes exact.

| Input and PCM SHA-256 prefix | First bit | Truth XOR | Winner XOR | Residual margin |
|---|---:|---:|---:|---:|
| Clock 7fe366f4df55d891 | 659 | 1 | 1 | 226639638 |
| Clock | 662 | 0 | 0 | 260177022 |
| Clock | 665 | 1 | 2 | 3392342748 |
| Clock | 673 | 0 | 1 | 410992566 |
| Joint 0d1e9a319f644d85 | 643 | 2 | 2 | 13223287938 |
| Zero 5f7ee5f548762ab9 | 661 | 3 | 1 | 257582037 |
| Zero | 668 | 0 | 2 | 385557162 |
| Zero | 673 | 1 | 2 | 2025107650 |
| Positive 4a586aad5f2415e0 | 636 | 1 | 3 | 1996213791 |
| Positive | 665 | 3 | 2 | 6490134862 |
| Positive | 668 | 0 | 2 | 432766915 |

Clock and joint use 9240101, zero and positive use 9680101.
XOR numbering follows [978](force978-results.md). Maximum endpoint
error is 0.042973 sample on clock and 0.001943 on quarter-sample
inputs. Even the smaller timing errors coincide with wrong choices.
These selected cases assume known length and matching transmitter.

## Reproduction

Use [979 setup](split979-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/local981.py "$D" "$PAIRS" "$CLOCK" "$FACTORS" "$HELD"
```

[Driver](local981.py) verifies native parity and the [958](sample958-results.md)
windows, scoring each pair independently before combining choices.
Require exact table within one margin unit and endpoint maxima
within 0.000002 sample. Next test context interference using
reference neighbors strictly for diagnosis.
