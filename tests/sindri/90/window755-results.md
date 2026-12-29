# 755 · Three missed choices lack distinguishing samples in the score

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/8023921136c715e59da0d0f39f6e69f395e32e6f/SINDRI_BACKLOG.md)

**Reject a fractional timing correction alone.** Reapplying the actual
fractional shift to each template before fitting level and integer
lag gave zero paired gains or losses on the [754 lists](fraction754-results.md).
Both rules selected 14/24 exact byte sequences, 12 with clean status.
Seven lists lacked truth. The remaining three missed decisions were
all 7540102 with two alternatives. At lag zero the inner 2403 samples
were identical in each pair.

| Position and delay | Difference on flanks | Difference outside ±2160 | 753 fitted levels in candidate order | Selection |
|---|---|---|---|---|
| Center 0 | Yes | Yes | 0.801973 / 0.801967 | Wrong |
| Late 0 | Yes | No | 0.802016 / 0.803016 | Wrong |
| Center +0.45 | No | Yes | 0.796884 / 0.796884 | Tie |

The two wrong choices were nonclean. The only distinction inside
their scores came from fitting separate levels on the flanks.
Seven lists had at least one pair identical in the center. One had
a pair identical across both fit and scoring regions. Test shared
calibration on samples where all candidates agree, then include
the full waveform in the comparison. Do not promote nonclean events.

## Reproduction

Follow [754](fraction754-results.md#reproduction) including its cache.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/window755.py "$d/cache754" "$d/fraction754"
```

The [checker](window755.py) requires all 24 cached fades and first
checks the original winner outcomes, flags, lags and levels. Support
digits denote differing samples in the center, flanks and remainder,
in that order. Require the three support patterns above and final row
`all 17 14 14 0 0 1 12 0 7 1`. Keep the synthetic cache outside Git.
