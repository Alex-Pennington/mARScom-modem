# 1105 · A unique winner reverses bit 655 at step 691

December 30 · Sindri · P0 I22 · Preliminary [fixed comparison](lag1104-results.md#next-check-1105).
**Reject a tie explanation.** At the release of 655 plus two
steps the wrong path wins strictly. All 48 forced minima are
unique. Each wrong-minus-correct gap on the affected input drops
by 106 from 690 to 691. The control gaps stay constant.

| Repeat 0 omitted, additional site removed | 9680101 at 689 / 690 / 691 | 9680102 at 689 / 690 / 691 |
|---|---|---|
| None | −30 / −30 / −136 | 1016 / 1016 / 1016 |
| 1306 | 68 / 68 / −38 | 972 / 972 / 972 |
| 1339 | 54 / 54 / −52 | 990 / 990 / 990 |
| 1349 | 74 / 74 / −32 | 1016 / 1016 / 1016 |

On all three site removals the prefix through 660 goes from exact
at 689 and 690 to wrong at 649, 651, 655, 656, 659 and 660.
At 691 the winner matches the later 694 winner throughout their
shared prefix. It differs from the 683 winner only at 682 and 683
through step 683. Without extra removal those six positions are
wrong throughout. All control prefixes through 660 stay correct.
The [trace](turn1105.py) checks forced costs by summing paths and
counts optimal paths per constraint. No new signal or live change.

After [1033 setup](specificity1033-results.md) require exact results.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/turn1105.py "$D/obs1033"
~~~

## Next check 1106

Sindri, I22. Test whether the −106 shift is the one-step cost
difference between extensions of the two constrained winners at
690. Reoptimize the final bit, check both minima at 691 and
map any replacement predecessor on all eight contrasts.
