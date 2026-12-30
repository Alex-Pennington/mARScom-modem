# 1080 · Half feedback still has a repeat favoring the wrong word

December 29 · Sindri · P0 I22 Playback · Preliminary [frozen check](end1079-results.md#next-check-1080).
On saved 10500102 the [driver](repeat1080.py) reconstructs the
seven-error terminal competitor without using truth for selection.
Its encoding differs at 12 positions. Positive cost differences
favor truth. Compute each column before clipping and independently
check the total after summing and clipping to ±127.

| Input | Repeat 0 | Repeat 1 | Repeat 2 | Repeat 3 | Clip change | Total | Rolling / terminal errors |
|---|---:|---:|---:|---:|---:|---:|---|
| Stock | −86 | −278 | −30 | −2 | 0 | −396 | 10 / 10 |
| Half | 90 | −86 | 272 | 64 | 0 | 340 | 0 / 0 |
| Quarter | 172 | 4 | 428 | 94 | 0 | 698 | 0 / 0 |

Reject unanimity on half feedback. Repeat 1 still favors the rival.
On quarter feedback its positive contribution is just four. Clipping
has zero net effect in all three comparisons. Stock actually chooses
a different wrong word. Pairwise ordering alone cannot predict the
winner. No decision rule, threshold or general gain follows.

After [1050 setup](fresh1050-results.md#reproduction) require exact
costs and counts. The unit test forces clipping at both limits.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/repeat1080.py "$D/cache1050"
(cd tests/sindri/90 && python3 -B -m unittest test_repeat1080)
~~~

## Next check 1081

On the saved 10500102 trace, hold the three-error and seven-error
rivals fixed. At the existing attenuation levels 1/8 through 8/8
compare both against truth on full half and quarter feedback.
Check whether repeat 1 changes sign, whether total cost ordering
tracks actual rolling and terminal choices, and whether a third
word wins. No new signals, tuning or release changes.
