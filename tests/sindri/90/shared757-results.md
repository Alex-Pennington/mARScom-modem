# 757 · Every common error on the seven missing lists was already present intact

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/4bc21160983e32bef7befd392669cd0c489c6eae/SINDRI_BACKLOG.md)

**Do not attribute these shared errors to the fade alone.** Identify
bit positions wrong under all three timing hypotheses. On six of
seven [754](fraction754-results.md) lists without the transmitted
payload, all ten common errors also occurred on the corresponding
full, unfaded observation. All ten were in the first 1536 bits.
Counts are case-position pairs, with repeated payloads and noise.

| Seed and delay | Location | Intact wrong bits | Common errors | Range of errors per choice |
|---|---|---:|---:|---:|
| 7540102 +0.45 | Early | 2 | 2 | 2–3 |
| 7540104 0 | Early | 2 | 1 | 1–4 |
| 7540104 0 | Center | 2 | 1 | 1–3 |
| 7540104 0 | Late | 2 | 2 | 2–5 |
| 7540104 −0.45 | Early | 3 | 2 | 2–5 |
| 7540104 −0.45 | Center | 3 | 0 | 1–3 |
| 7540104 −0.45 | Late | 3 | 2 | 3–3 |

Every choice on these seven was nonclean. At 7540104 center −0.45
no bit was wrong on every path, yet no one path was exact. Keep this
separate from common errors. Four comparison lists with truth had
no common errors, including 7540102 center at both delays and late
zero, plus 7540101 center +0.45. No delivery change. Future noisy
intact work should isolate first-block errors upstream. Next challenge
the assumed zero minimum on independent shallow fades.

## Reproduction

Use the [754 scratch setup](fraction754-results.md#reproduction).

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/shared757.py
python3 -B "$p" . "$job" "$d/noise737" "$d/likelihood742" "$d/cache754" "$d/fraction754" > "$d/shared757"
python3 -B "$p" check "$d/fraction754" "$d/shared757"
```

The [checker](shared757.py) requires identical observed samples,
hypothesis waveforms, truth membership and flags on 11 lists.
It checks intact outcomes against 754 and matches file and stream
events. Require the table above and final rows
`controls 4 0 4 0 0 0 4 0` and `missing 7 6 17 10 10 0 7 0`.
Keep traces outside Git.
