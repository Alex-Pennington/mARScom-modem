# 748 · Conditional mean recovers both known-time failures with exact timing

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/533877e05af95fd80e0644df66ea93c1177bbd96/SINDRI_BACKLOG.md)

**Reject.** The estimated-time correction traded a nonclean wrong
on 7440104 early at RMS 4 for a clean wrong on previously restored
7370101 center at RMS 1. Five clean wrong EOMs remained. All 15 stock
payloads were wrong. The displaced recovery belongs to the experimental
740 comparison. File and stream events matched throughout.

| Same 15 selected inputs | 740 → 748 exact | Gains / losses | Wrong bits before → after | New bit errors vs 740 / stock | Clean wrong after |
|---|---:|---:|---:|---:|---:|
| Estimated timing | 10 → 10 | 1 / 1 | 7 → 5 | 1 / 5 | 5 |
| True timing | 13 → 15 | 2 / 0 | 2 → 0 | 0 / 0 | 0 |

Both [747 failures](stages747-results.md) were exact with true timing.
7420102 early at RMS 4 still had one error under estimated timing.
The other residuals were 7370101 center at RMS 1 and 4 and 7440104
late at RMS 1 and 4. Test averaging neighboring waveform estimates
before decoding. No generalization or release claim.

## Reproduction

Use [745](neighbors745-results.md#reproduction) through its saved log.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/mean748.py
python3 -B "$p" . "$job" "$d/noise737" "$d/likelihood742" "$d/mixture743" "$d/gap744" > "$d/mean748"
python3 -B "$p" check "$d/neighbors745" "$d/mean748"
```

The [driver](mean748.py) estimates the pre-fade central seven samples
by Gaussian conditioning on 65 observations, averaging the six
[743](mixture743-results.md) component estimates by likelihood.
Retain the previous outer inversion. Require agreement with the
direct covariance solve to 0.0001 PCM count before rounding. Expect
27 comparisons since the three controls share timing. Totals give
inputs, exact before and after, gains, losses, wrong bits before and
after, new errors vs 740 and stock, final clean wrongs and changes
of clean status (one estimated, zero known). Keep traces outside Git.
