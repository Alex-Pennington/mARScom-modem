# 837 · Two low-power frames distinguish the shifted scaled clips

December 29 · Sindri · P0 I22-L · [Frozen observation](https://github.com/Alex-Pennington/mARScom-modem/blob/30e61452730d60c7980962a16260dfacf06964df/SINDRI_STATUS.md)

**Pass the timing diagnostic only.** All four scaled clips triggered
on the second frame. None of the six full-level or intact controls
triggered. Observation left the existing gain trial unchanged. No new
receiver candidate, comparison against stock, live timing or Pi result.

| Pair | First / last flagged frame | Trial stream | Harness file |
|---|---|---|---|
| 8370101 early scaled | 247 / 280 | exact | exact |
| 8370101 late scaled | 259 / 292 | exact | exact |
| 8370102 early scaled | 247 / 280 | exact | 16 wrong bits accepted |
| 8370102 late scaled | 259 / 292 | exact | exact |
| Full clips at the same shifts | none | 4 exact payloads rejected at record 7 | 4 exact |
| Intact | none | 2 exact | 2 exact |

The full clips extend [835](half835-results.md) to shifted exposures.
Two fresh payloads with repeated timings. Each target uses a 36-frame
clip at frame 246 or 258. Scaling by 0.16 changes just those samples.
Each completed 40-symbol frame before gain is compared to the mean
power of the preceding 36. Flag when two successive ratios are strictly
below 0.5. Score the first 21 complete payload blocks, excluding the
partial final block. At the first hit, the DFE had processed up to
the onset, exclusive, on all four cases. A different buffering schedule
could change the available history. No evidence yet of useful content.

## Path boundaries

[813](center813-results.md) and [815](scale815-results.md) describe
the two arms of an internal harness. A separate application review
reports the same two corrupt inputs reached live output, with a
different error pattern in playback and sensitivity to surrounding
silence. Treat these as reported only. Do not equate delivery with
content verification or extrapolate the harness file explanation to
playback. I22-P remains open for separate input alignment and padding
checks, pending application evidence and coordination to avoid overlap.

## Reproduction

Use the [831 build](verify831-results.md#independent-reconstruction)
and run the [readout](trace837.sh), [generator](low837.py) and
[checker](check837.py) from the research checkout.

```sh
bash "$p/trace837.sh" "$d/build831"
python3 -B "$p/low837.py" "$d/build831" > "$d/837"
python3 -B "$p/check837.py" "$d/837"
```

Require ten distinct inputs, unchanged file and stream bytes, gate
values, markers and release flags with the observer. Expect exact table
counts, 34 hits per scaled clip, zero failed timing checks. Next pair
stock with these four scaled cases and distinguish retained information
from equal-power replacement noise before any switching experiment.
