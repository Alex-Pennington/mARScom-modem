# 732 · Both switches restore moderate dips and leave complete fades wrong

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Frozen scope](https://github.com/Alex-Pennington/mARScom-modem/blob/3ea36c87e640a861417f01c00c2ee2796791911a/SINDRI_BACKLOG.md)

**Reject unrestricted use.** Across four disjoint draws the [731](switch731-results.md)
switches restored all 20 nonzero-floor damaged first blocks. Each kept
12 native exact controls. Both left all four zero-floor blocks wrong.
A previous new error on 7230104/84 remains disqualifying.

[Captures](hold732.py) use clean seeds 7320101 and 7320103 and noisy
seeds 7320102 and 7320104. Each pairs full, quarter-level and short
controls with four centered 50 ms dips and two shifted dips. The
frozen file and stream decodes matched for each of 36 distinct inputs.
All 24 native wrongs had clean status, EOM and expected length. Each
condition within a seed shares the draw. Count the two paths once.

| Group | Cases | Native wrong bits | 725 residual bits | Switch to blend | Switch to fixed taps |
|---|---:|---:|---:|---:|---:|
| Full, low and short | 12 | 0 | 0 | 0 | 0 |
| .40, .35, .30 and two shifted .30 dips | 20 | 1,987 | 49 | 0 | 0 |
| Zero floor | 4 | 533 | 191 | 150 | 152 |

The switch condition selected 349 payload positions in 20 of 32
nonzero-floor inputs and 156 in four zero-floor inputs. It covered
every residual error of 725 on these inputs. Neither switch damaged
any native correct symbol or changed a short tail. Compared to 725,
the fixed switch did damage one previously corrected zero-floor symbol.
These are first-block decision estimates. No new receiver ran with
the switch, no end marker was recomputed and no protocol or
interoperability claim follows. The trial has only four independent
draws. Check whether any combination of the retained branch outputs
could reach all correct labels in a complete fade.

## Reproduction

Use [719 prerequisites](shadow719-results.md#reproduction) with the
pinned observer, Python 3.12.16, GCC 14.2.0 and NumPy 2.3.5.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/hold732.py" observe . "$job" > "$d/hold732"
test "$(wc -l < "$d/hold732")" -eq 36
python3 -B "$p/hold732.py" check . "$d/hold732"
```

Require exact totals. The [checker](switch731.py) labels 725 as base.
It verifies stock payload errors against transmitted bits and checks
all three estimates on the same stored observations. Keep traces private.
