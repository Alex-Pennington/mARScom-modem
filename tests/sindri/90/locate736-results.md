# 736 · Blind timing still misses two complete fades

December 28 · Sindri · P0 I23 · Preliminary x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/0f9c8d004ecba44bd95e9249c8156ee0041dd467/SINDRI_BACKLOG.md)

**Reject this locator.** On four new draws, waveform energy located
2/12 complete fades to the exact sample. Local curvature improved
that to 10/12. All 16 controls stayed unflagged. The [735 replay](center735-results.md)
showed that even one sample could matter. No payloads were decoded
in this test.

[Scan](locate736.py) the entire synthetic 48 kHz recording. Compare
32-sample mean square to the weaker of two 720-sample flanks at distances
480–1200 samples. Each flank must reach 5% of peak 720-sample energy.
Take the lowest ratio strictly below .0025. Search ±16 samples around
that estimate. Model the 50 ms cosine dip locally, invert eight samples
on each side, fill the center with the mean of its neighbors and minimize
the sum of squared second differences. Only the waveform enters location.

| Seeds | Early error | Centered error | Late error |
|---|---:|---:|---:|
| 7360101 clean | 0 | 0 | 0 |
| 7360102 noisy | 0 | 0 | +4 |
| 7360103 clean | 0 | 0 | 0 |
| 7360104 noisy | 0 | 0 | −1 |

Errors are estimated minus true sample after refinement. The sum of
absolute errors fell from 33 to five. Full, quarter-level, short and
.30 controls each supplied four negative cases. Within seed all three
positions reuse one waveform. The noisy channel applies noise before
the dip. The curvature score skips the central observation altogether.
Test that omission and challenge any reliance on a quantized zero
by adding noise after the dip.

## Reproduction

Use the [719 setup](shadow719-results.md#reproduction) with Python
3.12.16 and GCC 14.2.0. Only the transmitter runs from the scratch build.

```sh
python3 -B tests/sindri/90/locate736.py . "$job"
```

Require the 28 rows above. Columns are seed, arm, true center, energy
estimate, refined estimate and signed error. None indicates absence.
