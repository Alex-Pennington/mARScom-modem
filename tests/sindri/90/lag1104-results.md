# 1104 · Two extra steps introduce a wrong release at 655

December 30 · Sindri · P0 I22 Playback · Preliminary [lag test](persist1103-results.md#next-check-1104).
**Reject a fixed increase to 36.** Without erasing 1390 the two
targets recover in the three site-removal contrasts, but position
655 becomes wrong in each. With 1390 erased, 660 stays wrong and
659 also becomes wrong. These are simulated releases from saved
prefix metrics. Neither live output nor terminal paths changed.

| 9680101 after omission 0 | Gains | Losses | Wrong at both lags | Disagree with terminal at 34 → 36 |
|---|---|---|---|---|
| No site removed, either 1390 setting | None | None | 649 651 655 656 659 660 661 665 668 | 0 → 0 |
| Each of 1306, 1339, 1349 | 649 660 | 655 | None | 2 → 1 |
| Each plus erasing 1390 | 649 661 | 655 659 | 660 | 3 → 3 |

The [comparison](lag1104.py) checks all 1920 payload positions per
contrast against truth, lag 34 and terminal traceback. All eight
9680102 contrasts were exact throughout. The nine shared errors
on the unmodified omission show why terminal agreement alone is
insufficient. No new waveform or latency recommendation.

After [1033 setup](specificity1033-results.md), require exact sets.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/lag1104.py "$D/obs1033"
~~~

## Next check 1105

I22, Sindri. At 655 compare forced correct and wrong costs from
step 689 through 691 on the same eight original contrasts. Test
whether either adjacent release at 690 or 691 is a tie. Map any
new competitor against the 649 and 660 winners and verify costs
independently. No delay sweep.
