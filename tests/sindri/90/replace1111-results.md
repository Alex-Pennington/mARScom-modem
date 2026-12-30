# 1111 · A shared correct path loses 112 at step 693

December 30 · Sindri · P0 I22 · Preliminary [extension test](diverge1110-results.md#next-check-1111).
On 9680101 the same correct and wrong winners at 693 explain
655, 659, 660 and 661 within each erasure arm and site contrast.
**The change comes from the correct side.** With 1380 erased,
the best extension of the unique correct predecessor costs 144.
Replacing that predecessor saves 32, leaving a net 112 penalty.
There are two optimal wrong predecessors at 692. A representative
extends at zero cost and reaches the unique wrong optimum at 693.
With 1382 erased both unique predecessors extend optimally at
zero cost. A 655 release at 691 cannot see this change.

| Site omitted in addition to repeat 0 | Gap at 692 both arms | At 693 erase 1380 | At 693 erase 1382 |
|---|---:|---:|---:|
| None | −30 | −142 | −30 |
| 1306 | 68 | −44 | 68 |
| 1339 | 54 | −58 | 54 |
| 1349 | 74 | −38 | 74 |

On 9680102, all correct predecessors extend at −100 and
all gaps remain at least 834 at 693. Some wrong paths change.
No tie at 693. The [observer](replace1111.py) compares forced
minima with path sums, checks multiplicities and assigns equal
IDs to identical prefixes within each arm and contrast. The
selected perturbation is diagnostic only. Compare [later
releases](diverge1110-results.md) separately.

After [1033 setup](specificity1033-results.md) require exact values.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/replace1111.py "$D/obs1033"
~~~

## Next check 1112

I22, Sindri. At step 693 compare the winning correct path to
the best extension of its predecessor. Separate the prefix penalty
from the two coded observations at 1386 and 1387 and verify their
sum explains the 32 saving. Check both arms and all controls.
Then check when the common wrong prefix stops being optimal
for each affected bit, without changing the release delay.
