# 1113 · The smaller initial margin explains the delay at 1339

December 30 · Sindri · P0 I22 · Preliminary [timing check](saving1112-results.md#next-check-1113).
With repeat 0 and observation 1380 omitted from 9680101, subtract
64 from the step-692 gap to obtain the gap at both 699 and 700.
Of the three extra omissions, only 1339 starts below 64. Its
correct bit stays behind by 10 until step 701. All four tested
bits (655, 659, 660, 661) give identical gaps.

| Extra omission | 692 | 698 | 699 | 700 | 701 |
|---|---:|---:|---:|---:|---:|
| None | −30 | −120 | −94 | −94 | −30 |
| 1306 | 68 | −22 | 4 | 4 | 68 |
| 1339 | 54 | −36 | −10 | −10 | 54 |
| 1349 | 74 | −16 | 10 | 10 | 74 |

At every step 698–701 both constrained winners are unique and
identical across the four site contrasts for each bit. At 692
the wrong side has a tie. Its representative and multiplicity
match across sites. The [trace](delay1113.py) checks both costs
against the forced history, verifies path sums and compares both
prefixes and multiplicities with the no-site arm.

**Do not generalize the offset.** On control 9680102 the no-site
increment fails to predict six of twelve site and bit combinations
at 698–701, with absolute discrepancies up to 118 and different
constrained paths. Every control margin remains at least 834.
No new release policy or independent delivery evidence.

After [1033 setup](specificity1033-results.md) require exact values.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/delay1113.py "$D/obs1033"
~~~

## Next check 1114

I22, Sindri. Test whether the common shift at 699–700 requires
erasing 1380 by retaining that observation and repeating the
prefix comparison on the existing 9680101 and 9680102 site
contrasts. Require identity of both constrained winners at each
step for a shared-path attribution. Separate path changes from
margin changes and retain all controls.
