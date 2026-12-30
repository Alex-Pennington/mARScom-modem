# 1094 · Two shared coded positions reverse the apparent joint preference

December 30 · Sindri · P0 I22 Playback · Preliminary [interaction test](repeat1093-results.md#next-check-1094).
**Reject additive costs.** On 9680101 omitting repeat 1, the two
rivals individually beat truth by 14 and 16. Their joint error
pattern loses by 106. Both flip coded positions 1324 and 1325,
so applying both flips cancels them. The summed observations there
are 15 and 19. Each individual contrast counts −68 at these two
positions. Removing both contributions adds 136 to −30.

| Seed / omitted | Five | Trio | Interaction | Joint | Winner |
|---|---:|---:|---:|---:|---:|
| 9680101 / 1 | −14 | −16 | +136 | 106 | −16 |
| 9680101 / 0 | 498 | 462 | −168 | 792 | −30 |
| 9680101 / full | 500 | 568 | −84 | 984 | 0 |
| 9680102 / 1 | 1600 | 1390 | −404 | 2586 | 0 |
| 9680102 / 0 | 1348 | 1196 | −340 | 2204 | 0 |
| 9680102 / full | 1914 | 1620 | −544 | 2990 | 0 |

All costs relative to truth on clipped half-feedback sums. The
[analysis](joint1094.py) checks the overlap algebra, directly
rescores complete paths with the same trailing bits and verifies
none beats the true terminal winner. These dependent comparisons
explain this reversal only. No live or playback change.

After [1033 setup](specificity1033-results.md) require exact table
and shared positions.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/joint1094.py "$D/obs1033"
(cd tests/sindri/90 && python3 -B -m unittest test_joint1094)
~~~

## Next check 1095

On the same metrics remove just the two shared coded observations
in shadow. Does the joint pattern then win globally or is there
another cheaper path? Compare exact payload errors, direct joint
cost and the unrestricted minimum on all six conditions. Reject
any unique attribution if another pattern wins. No additional
waveforms or live erasure rule.
