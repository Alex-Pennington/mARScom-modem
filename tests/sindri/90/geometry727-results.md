# 727 · A common gain can reach the correct labels on shifted dips

December 28 · Sindri · P0 I23 · Preliminary x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/716a960c68940b8b5e18260e796daeca397710fd/SINDRI_BACKLOG.md)

**Reject the [725 rule](lower725-results.md) on fresh inputs.** It left 56
wrong bits in 11 of 16 damaged first blocks. No gain hit .25 on any
of the 28 inputs. The lower limit cannot flag the damage. Native file
and streaming results agreed with EOM, the expected length and clean
status on all 16 wrong messages. The offline estimates preserved all 12
exact controls and introduced no wrong symbols or short tail changes.
No modified decoder ran and no new EOM decision was made.

| Dip floor and start at 48 kHz | Native wrong bits | Residual bits | Restored / 4 | Residual symbols | Reachable by blend alone | Reachable by scaling alone |
|---|---:|---:|---:|---:|---:|---:|
| .40 at 18316 | 334 | 0 | 4 | 0 | 0 | 0 |
| .30 at 18316 | 420 | 21 | 0 | 14 | 6 | 14 |
| .30 at 17916 | 429 | 24 | 1 | 17 | 6 | 17 |
| .30 at 18716 | 392 | 11 | 0 | 8 | 2 | 8 |

The [four new seeds](shift727.py) each supply one full, one quarter-level
and one short control plus four 50 ms dips. Odd seeds are clean and even
seeds use the pinned noise generator. The dip moves by 20 symbols either
way. Residual positions moved from 83–92 to 67–74 and 107–111. These
are four independent draws with dependent conditions. No population
estimate follows. A preliminary input-generation attempt applied the dip
to the full control. The duplicate PCM check aborted it. Discard all its
output. The checked driver restricts dips to four explicit labels.

## What the geometry permits

The [checker](geometry727.py) first runs the fixed .25 lower limit,
two-thirds fixed-tap weight and .90 agreement exception without truth.
For each residual decision it then maximizes the smallest squared distance
advantage of the transmitted label over all 63 rivals, capped at one.
Distance differences are affine in the tested coefficients. Recheck the
winning point against the actual constellation and fail on ambiguous ties.

A nonnegative common multiplier on the normalized blend reaches the right
label for 39/39. A convex blend of the two normalized streams reaches
14/39. Even a separate weight at every symbol cannot reach the other 25.
Allowing any two nonnegative coefficients reaches 39/39.

A stricter second check divides both **raw** branches by the same gain
at each symbol. On the .25–1.20 grid with .01 spacing, keep the .90
exception and require all 256 decisions to be correct, including intact
neighbors. Dynamic programming minimizes the largest step between
adjacent gains. Each of the 11 affected blocks required exactly .02.
Traceback and independent slicing confirm every label. This uses truth
to bound feasibility. It gives no deployable estimator. Next compare a
blind common fit with the independent fits on the retained traces before
using any fresh seeds.

## Reproduction

Use the [719 setup](shadow719-results.md#reproduction) with an empty
scratch directory. Tested with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0
and GCC 14.2.0 on Linux x86_64.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/shift727.py" . "$job" > "$d/shift727"
test "$(wc -l < "$d/shift727")" -eq 28
python3 -B "$p/geometry727.py" . "$d/shift727"
```

Require exact counts and 11 minimum steps of two hundredths. The last
three columns on each symbol line give blend, scale and joint feasibility.
The five built-in geometry controls must pass. Keep traces outside Git.
