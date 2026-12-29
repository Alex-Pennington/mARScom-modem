# 746 · The central seven samples reproduce both true-time failures

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/5a3fac32ed87ebd9614725427a9311f5cca90152/SINDRI_BACKLOG.md)

**Localize the next experiment to the central fit.** In both
[745](neighbors745-results.md) failures at known timing, replacing
only offsets −3 through +3 with pre-fade PCM restored exact bytes.
Keeping only these seven fitted samples on the pre-fade waveform
reproduced both original errors. 7420102 also gained another error
in that condition, so the outer samples can affect the decision.

| Seed, position and post-fade RMS | Pre-fade wrong bits | Full 740 fit | Only outside impaired | Only seven impaired |
|---|---:|---:|---:|---:|
| 7420102 early 4 | 0 | 1 | 0 | 2 |
| 7420102 late 4 | 0 | 0 | 0 | 0 |
| 7420104 late 4 | 0 | 1 | 0 | 1 |
| 7420104 early 1 | 0 | 0 | 0 | 0 |

Both controls and all markers remained intact. All 16 paired file
and stream comparisons agreed on clean EOM and the returned bytes.
The pre-fade source already includes the seeded 900-count noise.
Access to that source and the true center makes this a synthetic
diagnostic only. The two failures were selected deliberately.
Next separate approximation error from the noise and rounding terms.

## Reproduction

Use [745 prerequisites](neighbors745-results.md#reproduction).
The [driver](split746.py) regenerates only seeds 7420102 and 7420104
and requires the known-time counts and clean flags from 745. No
saved logs needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/split746.py . "$job"
```

Expect four split rows. Fields after the key are full, outer-only and
inner-only wrong bit counts, their two overlaps with the full error
set, two new error counts relative to that set, then three clean
flags. Require the table above and all flags one.
