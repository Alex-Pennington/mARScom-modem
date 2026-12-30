# 1110 · Three collateral decisions are strict and diverge at step 693

December 30 · Sindri · P0 I22 · Preliminary [forced comparison](window1109-results.md#next-check-1110).
**Reject ties.** Across all four 9680101 contrasts the forced gaps
for bits 659, 660 and 661 first differ between arms at step 693.
At lag 36 the wrong-minus-correct costs differ by 126, 130 and
84 respectively in favor of erasing 1382. All 96 constrained
release minima across both seeds, arms and forced values are unique.

| Additional site omitted on 9680101 | Erase 1380 at releases 695 / 696 / 697 | Erase 1382 |
|---|---|---|
| None | −182 / −186 / −140 | −56 / −56 / −56 |
| 1306 | −84 / −88 / −42 | 42 / 42 / 42 |
| 1339 | −98 / −102 / −56 | 28 / 28 / 28 |
| 1349 | −78 / −82 / −36 | 48 / 48 / 48 |

With an additional omission, the two winning prefixes differ in
18, 19 and 18 bits at those releases, beginning at 649. An earlier
bit in that prefix can already have been released. Without the
additional omission, the first difference is 682. On 9680102
the winning prefixes match at all three releases with all margins
at least 834. All eight pairs agree on the terminal payload.

The [diagnostic](diverge1110.py) computes forced gap histories and
independently checks the costs of the constrained paths and winners.
This isolates collateral changes on related, selected erasures.
No decoder rule or estimate of frequency.

After [1033 setup](specificity1033-results.md) require exact tables.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/diverge1110.py "$D/obs1033"
~~~

## Next check 1111

Sindri, I22. For 659–661 compare the best extensions from 692 to
693 with newly optimized correct and wrong paths on both arms.
Determine whether one replaced predecessor explains all three gap
changes and whether it shares the 655 path. Require exact path costs
and separate control results. No rule based on selected positions.
