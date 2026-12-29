# 752 · A one-sample template advance changes seven of nine winners

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/30b80f70264a0561c37999ff9ee80c44abffb232/SINDRI_BACKLOG.md)

**Reject fixed-alignment ranking.** Keep the received waveform,
decoded alternatives, fade center hypotheses and weights unchanged.
Shift only the regenerated template by the indicated number of 48 kHz
samples. Positive means delay. All nine contested lists contained
truth. No ties occurred.

| Template shift | Exact / 9 | Exact with all matches clean | Wrong with a clean match | Wrong on four contested 751 lists |
|---:|---:|---:|---:|---:|
| 0 | 9 | 7 | 0 | 0 |
| −1 | 2 | 2 | 5 | 2 |
| +1 | 8 | 6 | 1 | 1 |
| −20 | 2 | 2 | 5 | 2 |
| +20 | 7 | 5 | 2 | 1 |

The same nine selected cases recur in every row. This tests the
ranking assumption, not a production receiver change. Count each
file/stream pair once. Never borrow a clean flag across alternatives.
The [750](rank750-results.md) and [751](flags751-results.md) results
depend on supplied alignment. Next fit timing and gain using disjoint
flanking samples before scoring the center.

## Reproduction

Use [751](flags751-results.md#reproduction) and the saved timing logs.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/align752.py
python3 -B "$p" . "$job" "$d/noise737" "$d/likelihood742" > "$d/align752"
python3 -B "$p" check "$d/align752"
```

The [driver](align752.py) requires all 45 comparisons, at least two
distinct payloads per case and exact zero-shift winners. The initial
case list stopped on a unanimous 7510103 center record. The contested
7510103 record was late. Use only the corrected list. Require the
table above. Checker columns are delay, count, exact, ties, exact
all-clean, wrong with any clean match and nonexact from 751.
