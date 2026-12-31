# 604jf · Coupling the two bits removes one of seven truth paths

December 30 · Sindri · P0 I01 / R03 · preliminary access bound.

**At most six votes can go to truth, and all six are attainable
simultaneously.** The unique plurality demonstrated in [604je](expand604je-results.md)
allowed two different view choices within one digit. Under a
shared blend the six votes would require the other 1,530 votes
to occupy at least 306 distinct words with no more than five each.

[Plan](expand604je-results.md#next-check-604jf) ·
[source](pair604jf.py) · [checks](test_pair604jf.py).
Freeze 40126412/8 at four tied and 25 released strict digits.
Keep the remaining 11 digits unchanged. On each path a free digit
takes a convex blend of raw and compensated observations with the
same coefficient on both bits. Paths may choose independently.

## Verified access

Only the seven paths that could return truth in the larger family
need checking. Indices are zero-based in training order.

| Path | Independent bits | Shared digit blend |
|---|---|---|
| 118 | Unique truth | Excluded by a single fixed rival |
| 253, 407, 547, 644, 974, 1315 | Unique truth | Unique truth on all six |

Use the [604it solver](cube604it-results.md) as a search aid.
For path 118, compute each digit's smaller rival advantage at
its two endpoints. The sum stays strictly positive. This
excludes even continuous shared blends. Rechecked the bound by
a separate traversal in transmitted order. For each positive
witness, quantize the weights to multiples of 2⁻²⁸ and require
an exact unique maximum, matching encoder score and an independent
suffix verification. No claim that a particular weight is required.

This is a hindsight ceiling and construction for the correct word
only. It leaves the wrong-word assignment open. No receiver
performance or integrity change.

## Reproduction

With the [604jd environment](assign604jd-results.md#reproduction)
from this directory run the following. The study used prior stored
observations. The standalone driver reconstructs the one fixture.

~~~sh
python3 -B -m unittest test_pair604jf test_cube604it
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -B pair604jf.py
~~~

## Next check 604jg

Sindri · P0 I01 / R03. Reserve the six verified shared blends.
Start every other path at its original agreement winner. Use the
604je assignment method with capacity five and one view choice
per whole digit, seed 604, at most twelve rounds on deficient
paths. Verify every selected pair and unique winner. A remaining
deficit applies only to the sampled alternatives. No receiver action.
