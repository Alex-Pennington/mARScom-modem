# 1081 · One repeat can oppose the aggregate through seven levels

December 30 · Sindri · P0 I22 Playback · Preliminary [frozen test](repeat1080-results.md#next-check-1081).
[Replay](compare1081.py) on 10500102 only. Scale rows 1314–1327 by
n/8 with truncation. Each entry gives repeat 1 / total cost difference
against the specified rival. Positive favors the transmitted word.

| n | Half vs 3 | Half vs 7 | Quarter vs 3 | Quarter vs 7 |
|---|---|---|---|---|
| 1 | −92 / −14 | −138 / 88 | −66 / 148 | −66 / 316 |
| 2 | −62 / 96 | −130 / 126 | −40 / 264 | −56 / 368 |
| 3 | −38 / 188 | −122 / 158 | −16 / 378 | −48 / 426 |
| 4 | −8 / 298 | −116 / 194 | 10 / 498 | −38 / 478 |
| 5 | 24 / 400 | −108 / 230 | 38 / 608 | −26 / 528 |
| 6 | 48 / 502 | −100 / 264 | 62 / 724 | −18 / 586 |
| 7 | 78 / 578 | −92 / 300 | 88 / 822 | −8 / 638 |
| 8 | 108 / 652 | −86 / 340 | 116 / 912 | 4 / 698 |

The aggregate minimum among these three words agrees with rolling
and terminal outputs at all 16 settings. Only half at 1/8 selects
the three-error word. Neither selects an unlisted word. Repeat 1
stays negative against the seven-error rival throughout half and
turns positive only at full strength on quarter. Reject individual
repeat agreement as necessary. These are dependent perturbations of
one trace with known rivals. No release test or independent gain.

After [1050 setup](fresh1050-results.md#reproduction), require exact
costs and choices. Index 0 is truth, 1 and 2 are the three- and
seven-error rivals, and −1 means an unlisted choice.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/compare1081.py "$D/cache1050"
~~~

## Next check 1082

Using the same saved trace, remove each repetition separately before
clipping at n = 1, 2 and 8. Test whether the actual rolling and
terminal choices still match the three-word minimum. Record ties,
unlisted choices and exact losses by repeat. Require unique truth
on every deletion before calling a setting stable. No decoder change.
