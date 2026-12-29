# 735 · A single sample of timing error can leave an accepted wrong payload

December 28 · Sindri · P0 I23 · Preliminary x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/370a38ffd4b53a0dc6428a620733fc3d9f2ec664/SINDRI_BACKLOG.md)

**Keep this as a known-envelope diagnostic only.** All four complete
fades from [732](hold732-results.md) became exact when inversion was
centered correctly and the lost sample was interpolated. Even one
sample of displacement at 48 kHz (20.83 microseconds) produced
clean wrong EOMs with the expected 240 bytes. These are controlled
replays of the same four inputs. They cannot estimate a blind gain.

| Center handling | Offset | Wrong bits on 7320101–104 | Exact / 4 |
|---|---:|---|---:|
| [734](inverse734-results.md) cap 50 | 0 | 5, 3, 1, 6 | 0 |
| Center left at zero | 0 | 0, 0, 0, 1 | 3 |
| Neighbor mean | 0 | 0, 0, 0, 0 | 4 |
| Neighbor mean | −1 | 1, 0, 0, 1 | 2 |
| Neighbor mean | +1 | 1, 1, 0, 2 | 1 |

[Use cap 1000](center735.py) so every noncentral sample can receive the
full inverse. The smallest noncentral envelope is sin(π/2400), above
.001. Interpolate only from the two adjacent corrected samples after
rounding. On the shifted controls the presumed center is wrong, so
both the scaling and the sample replaced change. The underlying PCM
hashes matched 732. All 16 native file and stream pairs agreed on
mode, clean EOM, 1920 bits and exact output bytes between paths.

These results distinguish the [733 mixture limit](cone733-results.md)
from irreversible loss of the whole payload. The simulator also scales
noise. The center in this experiment is supplied by the generator.
Test location from the waveform alone on disjoint draws before
considering a blind correction. No transmit samples enter inversion.

## Reproduction

Use [734 prerequisites](inverse734-results.md#reproduction).

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/center735.py . "$job" "$d/hold732"
```

Require exact event counts and errors. Columns give seed, floor,
interpolation flag, sample offset and [734 event fields](inverse734-results.md).
