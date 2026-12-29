# 749 · Averaging three waveform estimates leaves three clean wrong EOMs

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/9f6f860108fd3ad947caaad6425c3e4fc976ba2a/SINDRI_BACKLOG.md)

**Reject.** On the same 15 deliberately selected inputs, averaging
corrected PCM recovered 7370101 center at RMS 1 and 4. Three one-bit
errors survived with clean EOM on 7420102 early RMS 4 and 7440104
late RMS 1 and 4. All three positions had been correct in the otherwise
wrong stock payloads. No new errors arose relative to 748.

| Estimated timing | Exact | Wrong bits | Clean wrong | Exact gains / losses vs 748 |
|---|---:|---:|---:|---:|
| 748 | 10 | 5 | 5 | — |
| 749 | 12 | 3 | 3 | 2 / 0 |

No change in clean status. File and stream agreed on the returned
events. All stock payloads were wrong. This selected comparison
cannot establish a general gain or loss rate. Test whether the
observed samples can rank separate decoded hypotheses where
averaging fails, starting with fixed simulator alignment.

## Reproduction

Follow [748](mean748-results.md#reproduction) through the saved logs.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/average749.py
python3 -B "$p" . "$job" "$d/noise737" "$d/likelihood742" "$d/mixture743" "$d/gap744" > "$d/average749"
python3 -B "$p" check "$d/mean748" "$d/average749"
```

The [driver](average749.py) centers the common scoring window on
743, marginalizes over six noise components for each offset −1, 0
and +1, then averages the three 748 PCM outputs before decoding.
Require the exact checker row below, using the 748 totals format.

```text
average 15 10 12 2 0 5 3 0 3 3 0
```
