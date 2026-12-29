# 751 · Fresh aligned selections and their actual clean status

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/d6518b8425aa5461baed8f7c7330b5015689aa1a/SINDRI_BACKLOG.md)

**Ideal alignment only.** All 12 fresh fades produced correct clean
bytes after list reconstruction and ranking. Only four lists contained
competing bytes, so ranking itself was tested on four fresh decisions.
The two earlier nonclean winners remain nonclean and ineligible.
Never transfer a flag between payloads.

| Input group | Stock exact | Flagged fades | Multiple payloads | Selected exact | All matching events clean |
|---|---:|---:|---:|---:|---:|
| 7510101–104 early, center, late | 0/12 | 12 | 4 | 12/12 | 12/12 |
| Same seeds full and low | 8/8 | 0 | 0 | 8/8 | 8/8 |
| 7440104 late RMS 1 and 4 | 0/2 | 2 | 2 | 2/2 | 0/2 |

All fresh stock fades were clean wrong. Fresh paired byte gains and
losses were 12 and zero, with zero newly wrong selections. No ties,
mixed flags or file/stream disagreement. Four shared seeds at four
counts RMS are correlated. The [750](rank750-results.md) scorer
assumes exact transmitter alignment and level. Challenge alignment
before treating this diagnostic as a receiver candidate.

## Reproduction

Use [750 prerequisites](rank750-results.md#reproduction).

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/flags751.py
python3 -B "$p" . "$job" "$d/noise737" "$d/likelihood742" > "$d/flags751"
python3 -B "$p" check "$d/flags751"
```

The [driver](flags751.py) requires all 22 inputs. After group and
count, totals are flags, stock exact and clean, truth present, exact
winners, ties, contested lists, exact all-clean and all-nonclean
winners, mixed flags, byte losses, gains and wrong winners with a
clean event. Require the counts above. Keep logs outside Git.
