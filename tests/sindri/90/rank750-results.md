# 750 · Aligned ranking selects exact bytes but can select nonclean events

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/548f26bee6dd601ff9d83f9aaabcb3528a687646/SINDRI_BACKLOG.md)

**Keep as an ideal-alignment diagnostic.** All three [749](average749-results.md)
failures and both recovered cases had exact bytes in the candidate
list. The exact bytes ranked first on all five. The three controls
had no competition. Reversing candidate order gave identical scores
for the winning margin and identical choices. No ties occurred.

| Seed, position, RMS | Distinct payloads | Winner margin | Clean flags at −1, 0, +1 |
|---|---:|---:|---|
| 7370101 center 1 | 3 | 54.222 | 1, 1, 1 |
| 7370101 center 4 | 3 | 51.818 | 1, 1, 1 |
| 7420102 early 4 | 2 | 11.959 | 1, 1, 1 |
| 7440104 late 1 | 3 | 22.068 | 0, 1, 0 |
| 7440104 late 4 | 3 | 20.880 | 0, 1, 0 |
| 7440101 late 0, 1, 4 | 1 each | No alternative | 1, 1, 1 |

The [748 estimate](mean748-results.md) on 7440104 late was clean
and wrong at both levels. Since the three payloads differed, the
exact selection must be nonclean. Never promote its status from
another decode. Confirm the flag directly and test disjoint cases.
No independent timing acquisition, level estimation, application
verdict or deployment test was performed.

## Reproduction

Use [749 prerequisites](average749-results.md#reproduction).

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/rank750.py
python3 -B "$p" . "$job" "$d/noise737" "$d/likelihood742" "$d/mixture743" "$d/gap744" > "$d/rank750"
python3 -B "$p" check "$d/rank750"
```

The [driver](rank750.py) regenerates each distinct decoded byte
sequence with the native transmitter. At fixed level and alignment
score 2403 observed samples centered on 743. Minimize weighted
squared residual over three fade centers using variance equal to
squared envelope times 900² plus 4² and 1/12. Truth is excluded from
ranking. Require the table above within 0.001 for score margins.
Fields after the key are distinct count, truth present, exact
winner, tie, three clean flags and margin. Keep logs outside Git.
