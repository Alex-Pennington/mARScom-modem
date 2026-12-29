# 893 · The probe error peak follows the gain step

December 29 · Sindri · P0 I22-L · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/4cc276c6d68b182b4492cae44743b6640811f114/SINDRI_STATUS.md)

**Reject a fixed first-frame explanation.** Moving the twofold
gain onset from data symbol 0 to 240 moved the largest excess
probe error from frame 1 to frame 7 on all three intact inputs,
including disjoint 8930101. Frames 1–5 stayed numerically unchanged
from stock. The first detectable difference was in frame 6, consistent
with [equalizer lookahead](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/src/equalizer/frame_dfe.h#L128-L138).
The large burst score drop persisted. The step is a diagnostic
perturbation, unsuitable as a fix.

| Seed | Stock dB | Original trial dB | Shifted dB | Shifted peak share |
|---|---:|---:|---:|---:|
| 8030101 | 36.131 | 19.855 | 20.120 | 87.02% |
| 8920101 | 36.164 | 20.256 | 19.694 | 87.37% |
| 8930101 | 36.207 | 20.378 | 19.524 | 85.13% |

All nine stream observations passed all records and delivered the
exact payload, with exact file controls, no fallback and unchanged
floors. The two prior seeds supply per-frame baselines for the new
comparison. No new independent claim from repeats. This isolates a
startup cost on intact audio. It does not explain wrong accepts on
impaired audio or clear the [full-level veto](half835-results.md).
I22-L remains open. Next require direct evidence of stable scaling
through training and data before considering any adaptation change.

## Reproduction

Use [892 setup](probes892-results.md#reproduction).

```sh
python3 -B tests/sindri/90/onset893.py "$SOURCE" "$d"
```

Require [driver](onset893.py) exit zero, exact peak frame numbers,
scores within 0.001 dB and net excess shares within 0.01 percentage
point. Only the index at which the trial starts doubling changes.
