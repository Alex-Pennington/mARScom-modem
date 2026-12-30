# 604bi · All three unanimous phase winners are wrong

December 30 · Sindri · P0 I04 / I01 · Preliminary [agreement check](lags604bh-results.md#next-check-604bi).
**Reject agreement between the two phase lists as confirmation.**
With the 604bf score fixed, their unique leaders agree on three
of six selected blocks. Those leaders have 8, 23 and 15 errors.
None is present in the raw list. No intersection contains truth.
On 4802302 only the refined list contains truth, yet its best word
is the same eight-error rival chosen from the first list.

Each phase list has 1,536 words. A and B use first and refined
labels. R is the raw list. Columns after the intersection counts
give bit errors of the best word in each set. Commas retain both
leaders within the numerical tolerance. Only A and only B exclude
their mutual intersection. The final column scores all three lists
together.

| Seed / block | A ∩ B | Also R | R | Only A | Only B | A ∩ B best | Full A | Full B | Union |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 4803830 / 9 | 232 | 0 | 19, 23 | 15 | 21 | 18 | 18 | 21 | 21 |
| 4802302 / 4 | 379 | 0 | 23, 26 | 25 | 19 | 8 | 8 | 8 | 8 |
| 4905275 / 1 | 488 | 0 | 14 | 17 | 20 | 23 | 23 | 23 | 23 |
| 4803156 / 1 | 244 | 0 | 10 | 22 | 17 | 16 | 16 | 17 | 17 |
| 4904881 / 0 | 685 | 2 | 0 | 23 | 11 | 17 | 17 | 11 | 0 |
| 4906350 / 9 | 187 | 0 | 30 | 18 | 14 | 15 | 15 | 15 | 15 |

Only the raw lists on 4904881 and 4906350 contain truth among
the controls. Neither of the two triple matches is correct.
The [checker](shared604bi.py) keeps every leader within 1e−12
absolute plus 1e−12 relative of the best score. Count agreement
only for identical unique leaders. The raw-only near ties affect
neither phase agreement nor the full union. The two teachers reuse
the same observations, and the score was fitted on the three
discovery words. These six selected examples establish a failure
mode, with no estimate of frequency or end-to-end change.

After [604bg setup](proposals604bg-results.md) require the exact
table and tie checks.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/wid0_integrity/shared604bi.py "$SOURCE604AX"
(cd tests/wid0_integrity && python3 -B -m unittest test_shared604bi)
~~~

## Next check 604bj

I04 / I01, Sindri. For each unanimous wrong winner separate shared
membership from shared scoring. Rescore both fixed lists using
disjoint odd and even symbol positions, retaining only energy and
phase pairs entirely within each subset. Compare both allocations
of subsets to teachers. Require a unique identical winner for
confirmation. Reject on any surviving wrong agreement, and report
abstentions and any exact controls lost. The lists still share
training data, so no independence or gain claim.
