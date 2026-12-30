# 1109 · Three erasures repair 655 but one creates three more errors

December 30 · Sindri · P0 I22 · Preliminary [window check](collateral1108-results.md#next-check-1109).
**Reject uniqueness of 1383 and reject the single-bit margin as a
sufficient check.** At step 691, removals 1380, 1382 and 1383
produce identical forced cost differences on all eight contrasts.
Only 1382 duplicates the full 1383 outcome among the other eleven.

| Removed coded observation | Wrong minus correct at 655 on 9680101, repeat 0 omitted, in order none / 1306 / 1339 / 1349 additionally omitted |
|---|---|
| Baseline, 1372–1376 or 1381 | −136 / −38 / −52 / −32 |
| 1377 | −190 / −92 / −106 / −86 |
| 1378 | −132 / −34 / −48 / −28 |
| 1379 | −110 / −12 / −26 / −6 |
| 1380, 1382 or 1383 | −30 / 68 / 54 / 74 |

No ties in 96 single removals. On 9680102 all gaps stay positive
(minimum 938). For all three removals with a sign reversal, the
unmodified site contrast on 9680101 retains nine errors and the
four 9680102 controls remain exact. Terminal decisions never
change in these full comparisons.

On the three affected 9680101 contrasts, 1380 repairs 655 at lag
36 but adds 659, 660 and 661. At lag 34 it leaves 649 and 660,
adds 659 and 661, and adds 665 on the 1339 contrast only. By
comparison 1382 and [1383](collateral1108-results.md) repair
655 alone at lag 36 and 660 alone at lag 34. These are selected
counterfactuals on one source, not receiver regressions or gains.

After [1033 setup](specificity1033-results.md), require exact sets.
The [script](window1109.py) checks all gaps and all 1920 positions
for alternative rescues, using 1108 for the 1383 full comparison.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/window1109.py "$D/obs1033"
~~~

## Next check 1110

I22, Sindri. Locate the first forced-cost divergence for 659–661
after erasing 1380 versus 1382. At each lag-36 release compare
the constrained minima, path multiplicities and prefix differences.
Reject a tie explanation if all three wrong decisions are strict.
Keep terminal decisions and 9680102 as controls.
