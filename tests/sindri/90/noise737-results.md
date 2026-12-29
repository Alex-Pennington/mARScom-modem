# 737 · Central sample evidence does not reliably locate a complete fade

December 28 · Sindri · P0 I23 · Preliminary x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/0e316f49be3aa8388854528f0b6a643a40309204/SINDRI_BACKLOG.md)

**Reject the amended locator.** On 7370101 at the original position,
the selected sample one step early and the true center both quantized
to zero. The observation cannot uniquely localize the minimum by
itself. With four counts RMS of additional noise both methods failed
five of twelve times. The largest error was five samples.

[Keep the energy search](locate736.py) unchanged. [Add](noise737.py)
the squared central sample divided by sin²(π/2400) to the local
curvature cost. This gives the central observation the scale of the
first nonzero envelope sample. On the two previous misses it fixed
7360102 (+4 to zero) and left 7360104 one sample early. The selected
samples had values −21 and −3 respectively before the change.

| Additional noise RMS in PCM counts | Original exact / 12 | Amended exact / 12 | Gains / losses | Absolute error sum before / after | False flags / 16 |
|---|---:|---:|---:|---:|---:|
| 0 | 10 | 11 | 1 / 0 | 2 / 1 | 0 |
| 1 | 11 | 11 | 0 / 0 | 4 / 1 | 0 |
| 4 | 7 | 7 | 0 / 0 | 12 / 12 | 0 |

Use four fresh draws 7370101–104 with the [736 arms](locate736-results.md).
The two even seeds include noise before fading. All four use independent
Gaussian draws seeded by payload seed plus 37000000 after the dip,
paired across levels and conditions. RMS denotes the requested scale
before rounding and clamping. There were no missed detections. Full,
quarter-level, short and .30 controls remained unflagged. These
observations are correlated and are timing checks only. Next compare
receiver payload damage at the estimated and known centers to isolate
the effect of timing versus noise amplification.

## Reproduction

Use the [736 setup](locate736-results.md#reproduction) with Python 3.12.16.

```sh
set -eu
p=tests/sindri/90
python3 -B "$p/noise737.py" . "$job" > "$d/noise737"
python3 -B "$p/check737.py" "$d/noise737"
```

Require 86 rows and [exact counts](check737.py). The first two rows
diagnose existing misses and do not count toward the fresh totals.
Columns include the energy location, both refinements, signed errors
and the original selection and true center amplitudes. Keep traces private.
