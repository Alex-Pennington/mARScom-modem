# 761 · A flat-signal comparison removes the initial false flags

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/63d36adee345e2d2ba4d758fa70ce31e8a6aca47/SINDRI_BACKLOG.md)

**Advance to a paired native diagnostic.** Keep the [760 search](profile760-results.md)
and accept a fit only when its cost is lower than the fitted constant
variance cost on the same 2880 samples. No error threshold is fitted.
These scores use an approximate variance model, not calibrated odds.

| Cohort | Fades detected | False flags before → after |
|---|---:|---:|
| Retained 758 | 20/20 | 8/8 → 0/8 |
| Fresh 761 | 20/20 | 8/12 → 0/12 |

Fresh minima 0, .015, .045, .12 and .27 used the same centered
2400-sample dip and post-fade four-count RMS as 758 with seeds
7610101–104. Even seeds include 900 counts RMS before fading.
Controls include full, quarter-level and half-length messages.
For .27, 7610104 was located 29 samples late. At .015 it was
18 samples late. Detection alone establishes no byte recovery.
Check native outcomes on the stored inputs next.

## Reproduction

Use [759 prerequisites](depth759-results.md#reproduction). Supply
an unused private directory for the new observations.

```sh
set -eu
umask 077
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/flat761.py
python3 -B "$p" generate . "$job" "$d/cache761"
python3 -B "$p" "$d/cache759" "$d/cache761" > "$d/flat761"
```

The [driver](flat761.py) requires the exact file sets. Expect 60
rows giving seed, arm, signed offset, minimum, flat minus fitted
cost and final flag. A missing coarse trigger yields three None
values and flag zero. Require the table above. No payload scoring.
Keep all cache files and logs outside Git.
