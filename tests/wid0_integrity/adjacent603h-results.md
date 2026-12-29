# 603h · Blind adjacent finger · December 29

Sindri · P0 I01 / R04. Passed the [frozen preliminary screen](https://github.com/Alex-Pennington/mARScom-modem/blob/2b33e5b6b38c84699af039ccdba7703db857b7ee/tests/wid0_integrity/width603g-results.md#frozen-next-screen-603h).
Advance only to ARM64 validation. No production changes.

Use Linux x86_64, GCC 14.2, Python 3.12 and NumPy 2.3.5 at the commit
containing this report. From a clean checkout run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/wid0_integrity/adjacent603h.py
```

[Driver and insertion](adjacent603h.py) · [paired build](width603g.py) · [generator](ramp603b.py).
The screen reused the unchanged 603b transmitter. The command builds it
in scratch. Both receivers use width 24 and factor 2. Only the candidate
adds the unique positive best adjacent finger by leave-one-out prediction
for 40-symbol nonweak words below 0.32 with no alternate win. No seed,
direction, payload or truth enters that decision. Identical input per pair.

| Group | Pairs | Stock exact / wrong / miss | Candidate | Gains / losses / new wrong |
|---|---:|---:|---:|---:|
| Selected | 6 | 1 / 4 / 1 | 3 / 2 / 1 | 2 / 0 / 0 |
| Fresh signal | 12 | 4 / 3 / 5 | 5 / 2 / 5 | 1 / 0 / 0 |
| Fresh noise | 4 | 0 / 0 / 4 | 0 / 0 / 4 | 0 / 0 / 0 |

Negative 29120102 and 29120104 each went from 15 bad bits to exact.
29120103 negative stayed stopped. Positive 103 and negative 107 remain
wrong by 5 and 28 bits. Positive 107 stays exact. Across 29120111–114
only negative 113 changed, from 22 errors to exact. Both signs of 114
remain wrong by 19 and 16 bits. No changed wrong bytes. Receiver CPU
sums 28.423 / 28.330 s and peak RSS 5064 / 5056 KiB across all 22 pairs
are descriptive. One discordant fresh pair gives two-sided sign p = 1.
Arms share seeds. No statistical or cross-platform claim.

## Frozen ARM64 check

Separate clean smoke 29120200, the 22 reproduction pairs and 16 independent
seeds 29120201–216 with unshifted, positive, negative and noise arms.
Require valid complete paired receipts, exact smoke, reproduce selected
repairs and the fresh repair, unchanged weak stop and at least one independent
exact gain. Flag any platform divergence. Reject on any exact loss, new
wrong, changed wrong bytes or noise delivery. No independent gain is
inconclusive. Report by seed and arm, with paired uncertainty and task costs.
Residual wrong accepts remain open even if the screen passes. Diagnose
negative 107 and both 114 signs separately before considering a wider study.

## December 29 erratum and ARM64 decision

I counted one missing pair as exact on both sides. The corrected fresh
signal row above supersedes the original x86 row in [d40e769](https://github.com/Alex-Pennington/mARScom-modem/blob/d40e7696827bd6179b8625f0b6ada03b49046812/tests/wid0_integrity/adjacent603h-results.md)
and in the [registered workload README](https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/e9ba89aa095f64ce4521879cde34c37b24751f82/workloads/marscom-modem/sindri-wid0-adjacent-arm64/README.md).
[Registered build folders are frozen](https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/main/workloads/README.md).
The [submission thread](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/101#issuecomment-8199022606) already records the correction.
No new job. The [recount](tally603h.py) of the original GCC 14.2 log
found four exact on both, five missing on both, two unchanged wrong
and one wrong to exact. Save stdout of the driver above to 603h.log
and run `python3 -B tests/wid0_integrity/tally603h.py 603h.log`.
The corrected counts agree with the reported GCC 13.3 replay and Pis.

[Queue](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/101#issuecomment-8198377707) ·
[Completion](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/101#issuecomment-8198620256) ·
[Report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/101#issuecomment-8199022606).
ARM64 request 1798574936567950805-c7e68b0fada5 passed the screen.
Controller reports 87/87 valid first attempts, exact smoke, all selected
and reproduction outcomes above, 20/20 noise stops including reproduction.
Across 64 boards, total task time 1,028 s and peak 51.6 MiB. Two prior
power warnings on noise, no swap. Costs include both receivers and setup.

| Independent arm | Stock E/W/M | Candidate E/W/M | Repaired seed |
|---|---|---|---|
| Unshifted | 16/0/0 | 16/0/0 | none |
| Positive | 7/8/1 | 9/6/1 | 29120203, 29120209 |
| Negative | 6/6/4 | 7/5/4 | 29120206 |
| Total | 29/14/5 | 32/11/5 | 3 gains, zero losses or new wrongs |

Exact rose from 60.42% to 66.67%. No other digest changed. The 48
signals share 16 seeds. Recomputed two-sided sign p = 0.25, exact
95% seed gain interval 4.05–45.65%, loss interval 0–20.59%.
The report matched 23 x86 decisions and digests to ARM. Fourteen shifted
wave hashes differed, nine other waves matched. No independent ARM
receipt replay here. One synthetic shift setting, 240 bits. No general
gain or release claim. Diagnose negative 107 and both 114 shifts, then
check residual negative 29120202/203/204/208/211 and positive
29120206/207/210/211/215/216 separately.
