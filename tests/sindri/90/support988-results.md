# 988 · Two distinct six-bit rivals account for four overlapping losses

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/860989b932d194bb71721b7abccc40f2aad0d085/SINDRI_STATUS.md)

**Preliminary oracle comparison.** Three losses in [987](bounds987-results.md)
share pattern A at decoder bits 662,663,666,667,668,669. The
remaining loss uses B at 632,633,636,637,638,641, also the short
[970](rejoin970-results.md) rival. Compare one imposed error at a
time against the full reference payload using stock-fitted timing.
Positive rival minus reference cost favors the reference.

| Seed and timing | A soft | B soft | A PCM | B PCM |
|---|---:|---:|---:|---:|
| 9680101 zero | −54 | −202 | 15915090136 | 13940118899 |
| 9680101 positive | −36 | −202 | 15917855541 | 13914974409 |
| 9680101 negative | 426 | −22 | 15911096782 | 13914945508 |
| 9680102 zero | 2166 | 1302 | 21128259026 | 18959663762 |
| 9680102 positive | 2160 | 1314 | 21319682610 | 18848019616 |
| 9680102 negative | 2028 | 1306 | 21331697199 | 18849647869 |

Native costs prefer the wrong rival in five of six target
comparisons. PCM prefers truth in all twelve comparisons, including
controls, conditional on the full correct payload being available.
The two cost scales are different. No claim of independent
observations, list coverage or recovery.

## Reproduction

Use [968 inputs](held968-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/support988.py "$D" "$HELD"
```

[Driver](support988.py) checks the four enumerated minima by
re-encoding, six PCM fingerprints and native rolling parity.
Require the two exact patterns and table within one PCM unit.
Next test sign counts versus weighting before seeking new traces.
