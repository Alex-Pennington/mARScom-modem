# 939 · Two timing measurements remove twelve wrong preferences on fixed lists

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/81a296168925fd4395b97e05168a3f2eb06c163d/SINDRI_STATUS.md)

**Preliminary timing diagnostic.** Against [938](clock938-results.md)
on the same 72 comparisons, correct rankings increased from 60 to 72.
All 12 reversals were on intact controls. No losses or ties. Both
additional fractional conditions retained every correct preference.

| Clock ppm | Delay in samples | Correct | Max endpoint error, samples | Minimum margin |
|---:|---:|---:|---:|---:|
| 0 | ±8 | 24/24 | 0.000726 | 10967780287 |
| −10 | ±8 | 24/24 | 0.027683 | 10672749943 |
| +10 | ±8 | 24/24 | 0.024489 | 10698750481 |
| −17.5 | +5.25 | 12/12 | 0.040777 | 10698823187 |
| +17.5 | −3.75 | 12/12 | 0.046168 | 10835973317 |

Estimate the sample delay at the centers of the first and last
eligible 4800-sample windows. Both template RMS levels must exceed
1000 PCM units and normalized similarity must exceed 0.99999.
All pairs chose starts 24000 and 744000. Search normalized correlation
of their mean against received data within ±32 samples. Interpolate
the peak quadratically, then fit one line through the two delays.
Apply it identically to both hypotheses. Each residual fit drops 32
samples at each end. Margin is rival minus correct squared error.

**No receiver gain established.** The twelve cuts are dependent
and represent five seeds. Both anchors are outside the damaged
interval. The same linear interpolator generates and models drift.
Decoder paths were built before the impairment. Next distort the
audio before native decoding using a different interpolator and
measure list omissions separately from scoring errors.

## Reproduction

Reuse [938 setup](clock938-results.md#reproduction). The local
analysis reused temporary 937 waveform pairs outside Git. This
command regenerates the pairs from the same soft captures.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/slope939.py "$D" "$FRESH" "$CACHE" "$SHORT" "$PAIRS"
```

Require [driver](slope939.py) exit zero, 96 positive margins,
exact anchors, extrema within 0.000002 sample and one squared
PCM unit, and no endpoint error over 0.5 sample.
