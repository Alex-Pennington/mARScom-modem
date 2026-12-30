# 1106 · A replacement predecessor accounts for the entire gap change

December 30 · Sindri · P0 I22 · Preliminary [extension check](turn1105-results.md#next-check-1106).
On all four 9680101 contrasts the unique correct and wrong
constrained winners for 655 at 690 both have extension costs
118 and 0 for final bits 0 and 1. Their best extensions therefore
predict zero gap change. The correct extension remains optimal.
The actual wrong winner is 106 cheaper than its predicted extension
and differs from the prior wrong path at 673, 674, 677, 682, 684,
685, 686, 687, 688 and 689 through step 690. This explains the
full change, including the three reversals.

On all four 9680102 controls both paths extend optimally with
costs 0 and 108, and neither predecessor changes. [Check](extend1106.py)
requires unique constrained winners, agreement with the forced
cost history and independently recomputed path costs. No intervention.

After [1033 setup](specificity1033-results.md) require exact values.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/extend1106.py "$D/obs1033"
~~~

## Next check 1107

Sindri, I22. At 690 measure the penalty for the incoming wrong
prefix. Determine which coded metric at 691 pays that penalty,
then zero only that observation and compare both forced minima,
uniqueness and any third path across the same contrasts. No
receiver changes.
