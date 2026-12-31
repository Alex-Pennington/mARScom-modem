# 604jq · Five correct votes also force a tie or loss

December 30 · Sindri · P0 I01 / R03 · preliminary.

**A shared blend cannot win uniquely with five correct votes on
40126412/8 at the 28th release.** The original wrong leader must
retain at least five. This is a lower bound for one rival on a
selected observation. No delivery change or independent gain.

[Plan](retain604jp-results.md#next-check-604jq) · [code](guard604jq.py)
· [tests](test_guard604jq.py) · [feasible sets](sensitivity604jo-results.md).

## Five watched votes

Check all 33 feasible sets of five paths. Require correct unique
trellis wins on the named paths, allowing any other wins. For
each watched vote enumerate every possible strict defeat of the
original wrong leader. Reject a condition only with a positive
integer lower bound on a sum of differences required to be negative.
An exclusion using fewer truth paths also applies to supersets
under the same mask and challenge. The scalar encoder checks the
terms and minimum again on every use.

| Watched path | Challengers | Conditions | Excluded | Feasible |
|---|---:|---:|---:|---:|
| 366 | 1 | 33 | 33 | 0 |
| 288 | 3 | 99 | 99 | 0 |
| 279 | 4 | 132 | 132 | 0 |
| 819 | 4 | 132 | 131 | 1 |
| 845 | 4 | 132 | 126 | 6 |

Of 521 exclusions, 163 used a new certificate and 358 reused
one after verifying its support. The other seven conditions have
strict challenger witnesses with correct wins on all named paths.
These are local conditions and do not imply a winning assignment.

## Simultaneous losses and replacements

Number the five-path sets from zero in lexicographic order.
Only set 32 allows losses on both 819 and 845 separately. The
joint inequality excludes losing both together. When a single
vote changes, the same wrong word keeps a distinct vote below.

| Threatened vote | Set indices | Replacement | Strict alternatives excluded |
|---|---|---:|---:|
| 819 | 32 | 1500 | 5 |
| 845 | 24, 25, 27, 28 | 1500 | 20 |
| 845 | 26 | 1052 | 7 |
| 845 | 32 | 904 | 7 |

Path 1500 alone did not suffice. On sets 26 and 32 it could
change alongside 845. Other exploratory choices 280, 1448 and
748 also allowed simultaneous losses. The final proof fixes the
replacement by set and challenge, then checks its entire challenger
list. All 39 replacement exclusions and the one mutual exclusion
were independently checked in integer arithmetic. All paths must
have a unique winner. An abstention rule would need separate tests.

## Reproduction

Use the [604jo setup](sensitivity604jo-results.md#reproduction).
The driver rebuilds one signal and the feasible sets. The local
diagnostic reused the stored paired observations and 604jo witnesses.
Run from this directory. Require the exact condition counts and
no open branches. Certificate reuse can depend on the solver.

~~~sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -B -m unittest test_guard604jq test_retain604jp test_frontier604jn
python3 -B guard604jq.py
# Five votes 521 Counter({1500: 25, 1052: 7, 904: 7, 845: 1})
~~~

## Next check 604jr

Sindri · P0 I01 / R03. Check the remaining 63 four-path, 62
three-path and 33 two-path sets separately. Start with the first
four, three or two watched votes in the table. Require at least
as many votes for one rival as for truth or identify unresolved
regions. Verify any proposed win on all 1,536 paths. Do not infer
the smaller counts from larger sets.
