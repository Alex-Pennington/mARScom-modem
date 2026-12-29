# 741 · A lower timing error sum hides displaced centers

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/e33902af686d37c5d0ed70a1c7f67c392677073d/SINDRI_BACKLOG.md)

**Reject the local cubic timing rule.** Use the same 17 observations
for all 13 candidate centers within six samples of 737. Minimize
squared residual after projecting onto the four columns of the
fade-modulated cubic. Break ties by minimum displacement then earlier
position. No labels or clean signals enter selection.

| Group | 737 exact → 741 exact | Timing gains / losses | Final absolute sum / max, samples |
|---|---:|---:|---:|
| Two prior cases | 1 → 0 | 0 / 1 | 2 / 1 |
| 12 fades, RMS 0 | 11 → 10 | 0 / 1 | 2 / 1 |
| 12 fades, RMS 1 | 11 → 10 | 1 / 2 | 3 / 2 |
| 12 fades, RMS 4 | 7 → 9 | 3 / 1 | 3 / 1 |

The RMS 4 sum fell from 12 to 3, yet 7370101 late went from
five samples late to one early. 7370104 center moved one early
at every level. The prior 7360102 lost its exact position.
All 48 negative controls stayed unflagged by the unchanged
detector. These repeated observations test timing only. The
[740 replay](fit740-results.md) shows that even one sample
can matter. Test whether waveform covariance across a longer
window can constrain the fit without using the payload.

## Reproduction

Use [737](noise737-results.md#reproduction) and NumPy 2.3.5.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/timing741.py
python3 -B "$p" . "$job" "$d/noise737" > "$d/timing741"
python3 -B "$p" check "$d/noise737" "$d/timing741"
```

The [driver](timing741.py) checks that each projection annihilates
its model through absolute tolerance 1e−14. Require all 86 matching
keys and prior center records, no flags on controls and the exact
counts above. Keep logs outside Git.
