# 759 · Both depth and timing matter at a positive minimum

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/1d387f28512bb1fa177d761c259782a5dc0c5d94/SINDRI_BACKLOG.md)

**Keep this as a simulator diagnostic.** On [758](floor758-results.md)
the combination of supplied minimum and center restored all 16
positive-minimum payloads. Correct timing alone with the [748
zero-floor model](mean748-results.md) failed on every flagged input.
Correct minimum alone left four failures. Both interventions use
information unavailable to a receiver.

| Original detection | Profile | Center | Exact | Wrong bits | New errors vs stock |
|---|---|---|---:|---:|---:|
| Flagged | Actual | Actual | 9/9 | 0 | 0 |
| Flagged | Actual | Estimated | 5/9 | 81 | 34 |
| Flagged | Assumed zero | Actual | 0/9 | 74 | 44 |
| Missed | Actual | Actual | 7/7 | 0 | 0 |

The 103-sample timing miss on 7580102 at .03 accounts for 64 of
81 errors. The two 15-sample misses on 7580103 contributed 16.
7580104 at .01 had one remaining error at five samples early.
Every event was clean with matched file and stream output. No
alternative identifies which current payloads are correct in service.
Test joint estimation from received samples and include intact
controls before advancing.

## Reproduction

Follow [758](floor758-results.md#reproduction). Give the optional
cache a new private scratch directory. The [driver](depth759.py)
checks stock error counts, clean flags and detector locations
for all 28 inputs. For positive minima it divides by the specified
envelope before rounding and clipping, including at the center.

```sh
set -eu
umask 077
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/depth759.py
python3 -B "$p" . "$job" "$d/noise737" "$d/likelihood742" "$d/floor758" "$d/cache759" > "$d/depth759"
python3 -B "$p" check "$d/floor758" "$d/depth759"
```

Require all 34 comparisons and the table above. Final counts are
inputs, exact, wrong bits, new errors, clean wrongs and clean exacts.
Keep the cache outside Git.
