# 604jh · A 31-path subset still has only four available words

December 30 · Sindri · P0 I01 / R03 · preliminary assignment diagnostic.

**The shortfall drops from 31 to 11.** Of the 1,530 paths that
need a wrong alternative, 1,519 can now be assigned with a five-vote
cap. A set of 31 paths reaches only four words under the tested
choices. It requires at least 11 exits from that group. The deficit
is exact for these choices, with other paired blends still open.

[Plan](paired604jg-results.md#next-check-604jh) ·
[implementation](displace604jh.py) · [checks](test_displace604jh.py).
Keep the 25-digit crossing, the six verified truth paths and the
[604jg choices](paired604jg-results.md). Within the deficient set,
minimize each path's original winner's signed sum independently per
free digit, raw on equality. Both bits must use the same view.
Next target the earliest untried alternative discovered on each
remaining affected path. Recompute the matching after each round.

| Round | Targets tried | Maximum assigned | Deficient paths | Reachable words | Deficit |
|---|---:|---:|---:|---:|---:|
| Original | 0 | 1,499 | 506 | 95 | 31 |
| 1 | 506 | 1,519 | 31 | 4 | 11 |
| 2 | 16 | 1,519 | 31 | 4 | 11 |
| 3 | 2 | 1,519 | 31 | 4 | 11 |

No fourth target remained. Rechecked pairing, capacity, preserved
coordinates and unique winners for all 1,525 assigned paths
including the six truth witnesses. This changes no delivered
message and supplies no independent performance estimate.

## Reproduction

Use the [604jg setup](paired604jg-results.md#reproduction). The
analysis reused prior observations and assignments. The public
driver reconstructs this single fixture.

~~~sh
python3 -B -m unittest test_displace604jh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -B displace604jh.py
~~~

## Next check 604ji

Sindri · P0 I01 / R03. On the 31 remaining paths bound all possible
exits from the four words. A potential outside winner must beat
the original winner at that winner's worst independent-bit extreme.
Enumerate strict outrankers with an exact suffix bound, flag any
truncation and test paired-digit feasibility against all four.
At least 21 certified paths with no exit would exclude every paired
assignment. Count only verified exclusions or legal exit witnesses.
