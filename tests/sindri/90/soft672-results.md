# 672 · First-block confidence misses two corrupt C12800US messages

December 28 · P0 I23 · Sindri · [Plan](https://github.com/Alex-Pennington/mARScom-modem/blob/4e488907e48ad88cacadd7281a1f9739ed8512cd/tests/sindri/90/soft672-plan.md) · [Driver and checks](soft672.py)

**Preliminary decision. Reject the flag.** On each path the frozen first-block
minimum below four identified five of seven clean wrongs, missed two and
flagged three of 17 exact messages. All 24 outputs carried EOM, the clean
flag and the intended length. The paired file and streaming measurements
and decoded hashes agreed. No delivery change or candidate.

| Seed | Channel | Errors at .90 / .80 / .70 floor | Missed wrongs | Exact false alarms |
|---|---|---|---|---|
| 6720101 | Clean | 0 / 0 / 22 | .70 | None |
| 6720102 | Clean | 0 / 0 / 24 | .70 | None |
| 6720103 | Noise | 1 / 14 / 39 | None | Intact, short and quarter-level |
| 6720104 | Noise | 0 / 15 / 53 | None | None |

Against intact, the twelve dips cost seven exacts with no gains or
extensions. All twelve intact, low and short controls were exact.
There were 168 wrong bits, all in the first block, 40 at absolute
magnitude 50. This sample contains four independent payloads with
repeated treatments. No prevalence, application or hardware inference.

**No common lower bound works here.** The lowest exact minimum was
2.6534605 and the highest wrong minimum was 11.8322468. Even within
seed 6720103 the intact minimum 2.654046 was below the one-error
dip minimum 2.746411. A rule retaining the intact must miss this error.

A retrospective comparison tests an alternative explanation. The 24-error
6720102 dip scored higher than the intact 6720104 on minimum magnitude
(11.832 vs 8.782), minimum relative energy (0.62374 vs 0.61173) and
both block SNRs. Both had zero weak counts in the worst window.
Any rule treating an increase in these three quality measures and a
decrease in weak counts as always safer also fails on this pair.
Keep I23 open. Measure how distance to the nearest constellation point
changes across adjacent symbols compared with controls at matched SNR.
Protect every valid delivery and all 49 Appendix C recoveries.

## Reproduce

Use the [671 setup](soft671-results.md#reproduce) through assigning job
and d, Linux x86_64, GCC 14.2 and Python 3.12.16. Run only the disjoint
inputs. Require exact counts and magnitudes within 0.00001.

```sh
p=tests/sindri/90/soft672.py
python3 -B "$p" . "$job" > "$d/672"
python3 -B "$p" --check "$d/672"
```
