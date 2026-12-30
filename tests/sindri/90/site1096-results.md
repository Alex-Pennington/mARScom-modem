# 1096 · Seven individual observations can remove the nine-error lead

December 30 · Sindri · P0 I22 Playback · Preliminary [site check](erase1095-results.md#next-check-1096).
On 9680101 omitting repeat 0, the nine-error terminal path beats
truth by 30. Of 16 differing coded sites, seven individually
account for at least that lead. Zeroing each separately makes
the terminal decision exact. At 1309 the two paths tie. The
deterministic winner there gives no strict support for truth.

| Site | Original contribution | Rival minus truth after removal |
|---|---:|---:|
| 1301 | −58 | 28 |
| 1306 | −98 | 68 |
| 1309 | −30 | 0 |
| 1330 | −46 | 16 |
| 1339 | −84 | 54 |
| 1341 | −60 | 30 |
| 1349 | −104 | 74 |

All 21 matched removals on full 9680101 and both 9680102
conditions remain terminally exact. Original pair gaps on them
are 488, 2290 (omit 0) and 2750 (full). The [driver](site1096.py)
compares the direct pair to the unrestricted minimum for each
removal. Sites selected using known errors. No blind locator,
rolling improvement or receiver policy follows.

After [1033 setup](specificity1033-results.md) require exact values.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/site1096.py "$D/obs1033"
~~~

## Next check 1097

On the seven fixed deletion-0 contrasts check whether terminally
exact paths also release correctly at lag 34. Compare position sets
against the existing rolling errors and test all three controls for
new early damage. Separate the 1309 tie. No new waveform.
