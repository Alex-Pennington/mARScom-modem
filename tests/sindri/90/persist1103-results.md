# 1103 · Observation 1390 advances the reversal by two steps

December 30 · Sindri · P0 I22 Playback · Preliminary [persistence check](remove1102-results.md#next-check-1103).
With repeat 0 omitted on 9680101, each of the three site removals
1306, 1339 and 1349 gives the same result. Removing 1390 as well
shifts the first correct decision from 695 to 697 for both 649 and
660. Only steps 695 and 696 differ through position 660. At both,
649, 651, 655, 656, 659 and 660 differ. Neither target is wrong
again. No terminal payload changes in any of the eight comparisons.

| Contrast after erasing 1390 | First correct from 695 | Last wrong | Wrong steps per target from 695 | Terminal payload errors |
|---|---:|---:|---:|---:|
| 9680101 without further site removal | Never | 2339 | 1645 | 9 |
| 9680101 with each separate site removal | 697 | 696 | 2 | 0 |
| 9680102 all four contrasts | 695 | None | 0 | 0 |

The [observer](persist1103.py) checks the complete rolling and
terminal decisions against the saved metric paths. At steps 683
and 694 the earlier releases are already committed. No proposed
erasure, delay change, new waveform or live claim.

After [1033 setup](specificity1033-results.md) require exact values.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/persist1103.py "$D/obs1033"
~~~

## Next check 1104

Sindri, I22. Determine whether a fixed extra two steps after
each original release would help either bit or damage neighboring
correct decisions. Compare lag 34 and 36 over all 1920 positions
for the same eight contrasts with and without 1390. Report all
gains, losses, unchanged errors and terminal discrepancies.
Require both target repairs without collateral damage for any
further delay hypothesis. Analysis only.
