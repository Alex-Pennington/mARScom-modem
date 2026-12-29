# 934 · Both fresh noisy controls give identical exact paths

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/e7aec5e1417897ce0d48f7b1c6382f554350a76e/SINDRI_STATUS.md)

**Inconclusive for ranking.** Both fresh noisy recordings and both
intact controls return success, EOM and 240 exact bytes. No shared
wrong accepts, no distinct paths to score. These four exact controls
do not resolve the [known omission](support929-results.md) on
9240101 where neither path contains truth.

| Seed | Signal | Minimum block dB | Emitted errors | Final errors | Differing coded sites |
|---|---|---:|---:|---:|---:|
| 9340101 | Intact | 40.0 | 0 | 0 | 0 |
| 9340101 | Noise | 0.8 | 0 | 0 | 0 |
| 9340102 | Intact | 40.0 | 0 | 0 | 0 |
| 9340102 | Noise | 0.7 | 0 | 0 | 0 |

Native and instrumented stdout matched in each case. Reconstructed
emitted paths matched native bytes at all 7680 positions. No
waveform ranking was triggered. Keep the two-path veto. Next
test bounded list coverage with captured values only. No delivery
or admission changes and no reliability claim.

## Reproduction

Use [903 setup](play903-results.md#reproduction) through the build.
Run from modem root with the same toolchain as [924](fresh924-results.md).

```sh
PAIRS=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/coverage934.py "$D" "$PAIRS"
```

Require [driver](coverage934.py) exit zero, exact table and four
absent deltas. Noisy PCM SHA-256 prefixes are bea0e424ff15eee5 and
669c4b5784a709ae respectively. Keep temporary captures outside Git.
