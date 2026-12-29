# 745 · A wrong bit survives all three neighboring center choices

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/ade0a4cc91ed52097c735583f8df11359fcf4d91/SINDRI_BACKLOG.md)

**Reject the three-way vote.** Use the [740 fit](fit740-results.md)
at the [743 estimate](mixture743-results.md) and both adjacent times.
On 7420102 early at RMS 4 the three clean EOMs had 4, 2 and 1 wrong
bits respectively. One bit was wrong in all three. The last arm
used true timing. On 7420104 late at RMS 4, true timing produced
one clean wrong bit while the estimate one sample early was exact.
Perfect timing therefore does not suffice for this fit.

| Selected timing group | Inputs | Estimated exact | Clean wrong at estimate | True time exact | Any exact | Unanimous exact | Bit vote exact |
|---|---:|---:|---:|---:|---:|---:|---:|
| Neither timing rule exact | 8 | 3 | 4 | 7 | 7 | 3 | 3 |
| 737 exact displaced by 743 | 4 | 4 | 0 | 3 | 4 | 0 | 4 |
| 7440101 late controls | 3 | 3 | 0 | 3 | 3 | 3 | 3 |

The other estimated wrong was 7440104 early at RMS 4, nonclean.
All 15 stock payloads were wrong. The estimated and majority
arms each introduced six erroneous bit positions relative to stock
across the eight shared timing misses. Neither gained or lost a
whole exact payload against the other. Six unanimous payloads were
exact, but requiring unanimity would discard four exact estimated
recoveries. No valid stock-exact delivery or general rate is tested.
File and stream agreed on all events. Count each input once.
The true and best-of-three scores are diagnostic only.

## Reproduction

Follow [744](gap744-results.md#reproduction) and retain the scratch
logs. The [driver](neighbors745.py) verifies the selected timing
pairs and compares error sets by bit position. The vote is wrong
where at least two arms are wrong. The common set uses all three.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/neighbors745.py
python3 -B "$p" . "$job" "$d/noise737" "$d/likelihood742" "$d/mixture743" "$d/gap744" > "$d/neighbors745"
python3 -B "$p" check "$d/noise737" "$d/mixture743" "$d/gap744" "$d/neighbors745"
```

Require 15 neighbor records with the above counts. Totals give group
size, stock exact, estimate exact and clean wrong, any and true-time
exact, unanimous and unanimous wrong, any common error, vote exact,
vote losses and gains, then introduced bit errors for estimate and vote.
Keep traces outside Git. Next isolate the central seven samples from
the surrounding waveform on the two known-time failures.
