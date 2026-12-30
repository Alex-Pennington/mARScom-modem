# 604bh · Removing lag two helps the target but worsens the exact control

December 30 · Sindri · P0 I01 / I04 · Preliminary [omission check](proposals604bg-results.md#next-check-604bh).
**Reject all eight omissions.** Only dropping lag 2 gives 4802302
block 4 a unique win. On exact control 4906350 block 9 the number of
rivals above truth increases from 183 to 513. Even the best single
omission there leaves seven rivals. Control 4904881 block 0 stays
exact throughout. No saved signal, live receiver or delivery changed.

The [diagnostic](lags604bh.py) holds the 604bg depth-24 lists and
604bf discovery fit fixed. Subtract one lag term at a time without
renormalizing. Check the nine terms against every full margin,
compare all rivals, and reject ties. Values below count the rivals
ahead of truth and give the largest normalized rival margin.

| Lag omitted | 4802302 | 4904881 | 4906350 |
|---|---:|---:|---:|
| None | 3 / +0.013736 | 0 / −0.081396 | 183 / +0.058969 |
| 1 | 4 / +0.007986 | 0 / −0.066203 | 1453 / +0.078883 |
| 2 | 0 / −0.003784 | 0 / −0.063139 | 513 / +0.063216 |
| 3 | 2 / +0.006836 | 0 / −0.053718 | 185 / +0.053952 |
| 4 | 2 / +0.014213 | 0 / −0.079710 | 7 / +0.008902 |
| 5 | 5 / +0.018894 | 0 / −0.068399 | 17 / +0.029987 |
| 6 | 4 / +0.013755 | 0 / −0.076447 | 33 / +0.034149 |
| 7 | 2 / +0.015713 | 0 / −0.081961 | 52 / +0.043835 |
| 8 | 3 / +0.016289 | 0 / −0.080725 | 124 / +0.052267 |

None of the three 4802302 rivals is in the raw list. The worst
has eight wrong bits and occurs under both teachers, at zero-based
indices 243 and 244. The other two occur only under first labels
(25 errors, 1157) or refined labels (19 errors, 954). Agreement
would endorse the worst rival. The raw component favors truth
against all three. Lag 2 contributes +0.017520, +0.008744 and
+0.005764 respectively, exceeding their full margins of +0.013736,
+0.004752 and +0.000291. A score reversal on a fitted discovery
word is insufficient for validation. The two other missing targets
remain outside these lists.

After [604bg setup](proposals604bg-results.md), require all counts,
signs and source indices exactly, margins within 0.00001.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/wid0_integrity/lags604bh.py "$SOURCE604AX"
~~~

## Next check 604bi

I04 / I01, Sindri. Separate agreement from shared failure. On
these same three lists, count the intersection of the two phase
lists, determine if truth is shared, and compare first-only,
refined-only and shared wrong winners against the raw list.
Check the same classification on 4803830, 4905275 and 4803156.
Reject agreement as sufficient on any shared wrong winner. Keep
the 604bf score fixed. No new weights or capture.
