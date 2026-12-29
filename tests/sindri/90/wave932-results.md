# 932 · The true waveform beats all six known alternatives in the damaged interval

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/32acd0b8ce27d6bb47ba8df17424b1f1face0879/SINDRI_STATUS.md)

**Preliminary.** The [930](erase930-results.md) alternatives are
distinguishable in the original 48 kHz samples under known alignment,
known damage boundaries and a matched transmitter. In contrast to
the [terminal path cost](sign931-results.md), least squares favors
truth on both noisy inputs. Neither signal is a fresh holdout.

| Seed | Signal | Stock minus truth | Alternative A minus truth | Alternative B minus truth |
|---|---|---:|---:|---:|
| 9240101 | Intact | 152480863501 | 268200940834 | 181935502243 |
| 9240101 | Noise | 1477190086 | 2522038039 | 1335578482 |
| 8080114 | Intact | 181936644841 | 152483096891 | 296253317070 |
| 8080114 | Noise | 1720316673 | 1873924670 | 2537842413 |

Columns name fixed payload templates from the noisy incidents.
The intact rows use those same templates as negative controls.
Stock flips bits 653 and 656 on 9240101, or 659 and 661 on the short
8080114 cut. A and B are the distinct other wrong sets in the
[driver](wave932.py), zero-based LSB first. Each cost sums squared
PCM residuals after fitting a separate positive scalar on samples
254400 through 283199 inclusive. Differences are rounded once.
Absolute costs across signals are incomparable because the generator
rescales noise. The closer wrong alternative on noisy 9240101 still
has five wrong bits. No receiver or admission change. Next remove
knowledge of the damaged interval and check for a ranking reversal.

## Reproduction

Use [903 setup](play903-results.md#reproduction) through the build.
From modem root on Linux x86_64, Python 3.12.16 and NumPy 2.3.5, run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/wave932.py "$D"
```

Require both noisy PCM hashes, winner zero on all four rows and
each cost difference within one unit of the table.
