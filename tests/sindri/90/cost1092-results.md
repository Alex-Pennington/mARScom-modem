# 1092 · A strict two-unit preference overturns three correct releases

December 30 · Sindri · P0 I22 Playback · Preliminary [cost test](trio1091-results.md#next-check-1092).
**Reject tie handling as the explanation.** On 9680101 with repeat
1 omitted, the best wrong-bit path becomes strictly cheaper for
all three positions at 703 and stays cheaper. The other three
conditions strictly favor truth from release through termination.

| Seed / omitted repeat | Bit | Release | 702 | 703 | Terminal |
|---|---|---:|---:|---:|---:|
| 9680101 / 0 | 662 | 122 | 204 | 204 | 336 |
| 9680101 / 0 | 663 | 172 | 204 | 204 | 298 |
| 9680101 / 0 | 664 | 172 | 160 | 160 | 160 |
| 9680101 / 1 | 662–664 each | 62 | 60 | −2 | −2 |
| 9680102 / 0 | 662–663 each | 880 | 880 | 880 | 880 |
| 9680102 / 0 | 664 | 996 | 962 | 962 | 996 |
| 9680102 / 1 | 662 | 844 | 844 | 844 | 844 |
| 9680102 / 1 | 663 | 920 | 920 | 920 | 920 |
| 9680102 / 1 | 664 | 952 | 952 | 952 | 952 |

Columns give forced wrong cost minus forced correct cost in integer
decoder units. Release is bit index plus 34. The [driver](cost1092.py)
checks winner membership at every step and directly sums the winner
cost at each listed step. These are dependent constraints and saved
three-copy observations. No independent receivers or live changes.

After [1033 setup](specificity1033-results.md), require the table
exactly and no other sign changes after release.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/cost1092.py "$D/obs1033"
(cd tests/sindri/90 && python3 -B -m unittest test_cost1092)
~~~

## Next check 1093

For the 9680101 terminal trio alone versus truth, account for each
repeat's cost and clipping. Does the direct path difference equal
−2 with repeat 1 removed, and does adding it back restore a strict
correct preference? Compare deletion 0 and both 9680102 deletions
with the same bit mask. Separate the nine-error rolling rivals in
[1035](rival1035-results.md). No policy change.
