# 1073 · The fixed rival loses before the intersection becomes unique

December 29 · Sindri · P0 I22 Playback · Preliminary [frozen check](cost1072-results.md#next-check-1073).

On saved native 10500102 the [driver](cross1073.py) scales only
steps 657–663. Each path cost compares the same three-error rival
to truth. Positive favors truth. All 14 projections cross once,
without ties. Pair and triple labels name half-feedback columns.
A q label identifies the one column left at stock with quarter
feedback elsewhere.

| Eighths | Cost gap range | First positive | Intersection errors |
|---|---|---|---|
| 1 | −230 to 76 | q1, q3 | 3 |
| 2 | −144 to 198 | 012, 023, q0, q2 | 0 and 7 |
| 3 | −72 to 318 | 02, 03, 23, 013, 123 | 0 and 7 |
| 4 | 16 to 446 | 01, 12, 13 | 0 and 7 |
| 5 | 96 to 560 | none | 0 and 7 |
| 6 | 148 to 682 | none | 0 |
| 7 | 180 to 802 | none | 0 |
| 8 | 220 to 916 | none | 0 |

Truth beats the fixed rival everywhere by 4/8. A seven-error
alternative remains through 5/8. Exact singleton membership returns
at 6/8 and persists. This artificial attenuation test is conditional
on a single saved trajectory. Do not use it as a receiver threshold.

After [1050 setup](fresh1050-results.md#reproduction), require exact table.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/cross1073.py "$D/cache1050"
~~~

## Next check 1074

Check whether the seven-error words are identical from 2/8 to 5/8.
Track which supporting projection disappears at 6/8. Compare actual
pairwise costs to truth and verify whether all support losses follow
cost sign changes. If not, isolate ties or competing words.
