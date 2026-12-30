# 1114 · Retaining 1380 reverses the gap shift

December 30 · Sindri · P0 I22 · Preliminary [site control](delay1113-results.md#next-check-1114).
With observation 1380 retained on 9680101, the change from 692
to 699 is +38 instead of −64. Site 1339 now ties at 692 and
strictly favors the correct bit at every sampled step from 698
to 701. Reject transfer of the 64 penalty outside the erasure.

| Extra omission after repeat 0 | 692 | 698 | 699 | 700 | 701 |
|---|---:|---:|---:|---:|---:|
| None | −84 | −72 | −46 | −30 | −30 |
| 1306 | 14 | 26 | 52 | 68 | 68 |
| 1339 | 0 | 12 | 38 | 54 | 54 |
| 1349 | 20 | 32 | 58 | 74 | 74 |

The [test](retain1114.py) checks both constrained winners across
site contrasts separately for 655, 659, 660 and 661. All four
have the table above. At 692, 698, 699 and 701 the unique paths
match across sites for each forced value. At 700 the gap relation
holds but path uniqueness fails. The tie between forced values
at 692 for 1339 differs from multiplicity within a forced value.
On 9680102 six of twelve site and bit contrasts deviate from the
no-site shift by up to 118. All margins remain at least 834.
No general rule or change to released payloads.

After [1033 setup](specificity1033-results.md) require exact gaps.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/retain1114.py "$D/obs1033"
~~~

## Next check 1115

Sindri, I22. Identify which forced paths tie at 700 on 9680101,
then check which extensions survive at 701 against both forced
minima. Require complete enumeration of tied paths and agreement
with independent costs. Keep 9680102 and the no-site contrasts.
