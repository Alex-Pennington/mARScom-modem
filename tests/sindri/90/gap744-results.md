# 744 · A gap threshold cannot retain every correct timing choice

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/d6b7b7d44310bb45441ce53e6cb18873fe695011/SINDRI_BACKLOG.md)

**Reject.** On the prior records, switching to 743 to correct
7370103 center at RMS 4 requires a threshold at most 0.9292.
That switch also moves 7420102 late at RMS 4 away from truth
(gap 3.6534). Testing every distinct gap plus both constant choices
confirms the trade. The best threshold is a retrospective bound.

| Exact centers | Prior 110 | Disjoint 36 |
|---|---:|---:|
| Both correct | 91 | 24 |
| Only 737 correct | 4 | 0 |
| Only 743 correct | 11 | 8 |
| Neither correct | 4 | 4 |
| Oracle choosing one of those two | 106 | 32 |
| Best threshold | 103 | 32 |
| Most gains without losses | 6 | 8 |
| Frozen switch exact | 96 | 27 |
| Frozen gains / losses vs 737 | 1 / 0 | 3 / 0 |

Switch to 743 if twice the log likelihood ratio against its
runner-up reaches twice log(99). Otherwise keep 737. This compares
only two scores and gives no calibrated probability. The fixed rule
used the mixture on 75 prior and 25 fresh fades including agreements.
No missed detections or false flags on the 144 prior and 48 new
negative controls. Repeated levels and positions share payloads.
All 12 mixture misses were one sample off. Test if the two neighbors
give independently distinguishable payloads on those cases. Timing
counts alone cannot establish a safe delivery decision.

## Reproduction

Use [743](mixture743-results.md#reproduction) with both saved logs.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/gap744.py
python3 -B "$p" . "$job" "$d/noise737" "$d/likelihood742" > "$d/gap744"
python3 -B "$p" check "$d/noise737" "$d/mixture743" "$d/gap744"
```

The [driver](gap744.py) generates only seeds 7440101–104, checks
the 254 saved and 84 new fit rows and reports the exact table above.
Keep all logs outside Git.
