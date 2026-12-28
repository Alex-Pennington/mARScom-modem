# 707 · One wrong 150L stream escapes the fixed residual test

December 28 · Sindri · P0 I24 · Preliminary Linux x86_64 · [Frozen scope](https://github.com/Alex-Pennington/mARScom-modem/blob/153cf98e5851b5868252b81cb6eb2dfac370f84f/SINDRI_BACKLOG.md)

**Reject the [706](offset706-results.md) count at 0.12.** In 36 streams
all released 90 bytes at 15.040 input seconds and accepted 300 bytes at
explicit EOM without fallback. Six first blocks and final deliveries
were wrong by one bit, six losses and no gains or extensions against
matched intact. All six were the six-position sign change. The fixed
score missed seed 7070101 at 18 dB. Its four smallest opposite-symbol
RMS values were 0.09905, 0.10308, 0.13909 and 0.14064.

[Generate](noise707.py) disjoint twins 7070101 at bit 2 with −3 samples
and 7070102 at bit 102 with +3 samples. Use 706 windows and −1.25 gain,
also intact and muted. Filter Gaussian noise with the same FIR and scale
relative to the first intact filtered source over samples [254520,484920).
Reuse one draw per seed across arms and levels before common half gain.
No clipping. These dependent synthetic tests give no field estimate.

| Added noise | Exact | Wrong | Fixed flags on wrong | Probe-scaled flags on wrong | Flags on exact, any |
|---|---:|---:|---:|---:|---:|
| None | 10 | 2 | 2 | 2 | 0 |
| 24 dB | 10 | 2 | 2 | 2 | 0 |
| 18 dB | 10 | 2 | 1 | 2 | 0 |

## Why the reference matters · I24a

[Check](check707.py) the same stored decisions with a second exploratory
cutoff of max(0.12, twice the RMS error over 5,760 probes). Count at least
four as before. Both probe references give the scaled totals above.
The [codec](../../../third_party/m110-modem/src/modem/m110a_codec.h)
transmits Walsh patterns 5 and 4 in frames 286 and 287 for 150L. Its
probe SNR routine expects the scrambler alone. Sixteen opposite signs
contribute about 64/5760 squared error even in clean conditions.
On four intact noiseless observations, using the known pattern reduced
unit-phasor RMS from 0.10591–0.10600 to 0.01716–0.01719. At 18 dB,
two and one positions respectively on the exact reversed twins met
the ordinary scaled cutoff versus zero with D1/D2 accounted for.
No decoder change. Test the effect of the reference on soft metrics
and decisions separately before inferring any decode benefit.

Adaptive evidence remains exploratory. If seven or more of the ten
differing positions reverse cleanly, fewer than four may disagree with
the wrong path. Test that boundary before treating this as a candidate.

## Reproduction

Reuse [706 tools](offset706-results.md#reproduction), NumPy 2.3.5 and
SciPy 1.17.0. The checker reconstructs noise, PCM, block timing, payloads
and first-block disagreement counts. Zero in the dB column means no
added noise. Compare counts exactly and printed RMS within 0.00001.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
python3 -B "$p/noise707.py" "$d/r652/stock" "$d/state" "$d/distance703" "$d/noise" > "$d/f707"
python3 -B "$p/check707.py" "$d/noise" "$d/metrics705"
```

Columns give seed, twin, gain, dB, disagreements, fixed count, ordinary
scaled count, D1/D2-aware count, both probe RMS values and sorted residuals.
Final groups give total and three flag counts for exact then wrong by level.
