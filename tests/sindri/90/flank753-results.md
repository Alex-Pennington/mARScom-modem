# 753 · Independent flank samples recover integer template alignment

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/8b6eb3e92b06fe8fda93e14f497efb54ce7eaee9/SINDRI_BACKLOG.md)

**Advance to fractional receive timing checks only.** Fit a positive
scale for each candidate at each integer lag from −24 through +24
using offsets 1202–2160 on either side of the estimated center. Retain
the least squared error lag. Rank the corrected templates over the
disjoint inner ±1201 using the [750 score](rank750-results.md).
Reject ties. Only the test generator sees the imposed delay.

| Template shift | [752](align752-results.md) exact | Fitted exact / 9 | Gains / losses | Exact lag | Exact all-clean |
|---|---:|---:|---:|---:|---:|
| 0 | 9 | 9 | 0 / 0 | 9 | 7 |
| −1 | 2 | 9 | 7 / 0 | 9 | 7 |
| +1 | 8 | 9 | 1 / 0 | 9 | 7 |
| −20 | 2 | 9 | 7 / 0 | 9 | 7 |
| +20 | 7 | 9 | 2 / 0 | 9 | 7 |

No ties or wrong selections. Both 7440104 late winners remained
nonclean at each offset. These are nine reused lists, with unchanged
receiver inputs and no independent delivery evidence. Check disjoint
waveforms with fractional timing before considering any candidate.

## Reproduction

Use [752 prerequisites](align752-results.md#reproduction) and its
saved timing inputs. No raw data belong in Git.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/flank753.py
python3 -B "$p" . "$job" "$d/noise737" "$d/likelihood742" > "$d/flank753"
python3 -B "$p" check "$d/flank753"
```

The [checker](flank753.py) requires 45 unique comparisons and verifies
the winning flags. Expect nine rows per offset, nine correct lags,
nine exact selections, zero ties, seven all-clean exact selections
and zero wrong selections with a clean match.
