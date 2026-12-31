# 604km · Digit 34 adds no feasible six-path groups

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**The same 358 groups can select the correct payload on at least
six specified paths at releases 30 and 31.** This leaves open how
many votes a wrong word must retain. One selected wrong EOM payload,
a shared vector of paired weights in the frozen digit order and a
unique winner on each path. No receiver change or delivery estimate.

[Plan](seven604kl-results.md#next-check-604km) · [driver](six604km.py)
· [tests](test_six604km.py) · [earlier census](six604kf-results.md)

## Classification

Of the 446 groups left by the seven-vote check, 348 are subsets of
verified sevens. Their witnesses may have more than six correct
paths. For the remaining 98 groups, 44 direct integer exclusions
produced 45 conflicts. Containment ruled out another 44 groups.
Ten had witnesses with exactly the specified six paths correct.

A fresh enumeration with the 433 accumulated conflicts retained
652 possible fives, 358 sixes, 130 sevens, 26 eights and two nines.
All groups of size six or larger matched the expected identities.
The fives are an upper bound only. Setting digit 34 to the
[raw endpoint](release604kh-results.md) preserves every earlier
witness. I also compared sorted path tuples directly with release
30. Neither list contained a group absent from the other.

## Ten additional witnesses at this step

Each row uses one blend. All 1,536 winners were checked independently
with the [rank verifier](rival604kj.py). Group indices start at zero
in sorted feasible order.

| Group | Correct | Original wrong leader | Strongest wrong word |
|---|---:|---:|---:|
| 0 | 6 | 139 | 237 |
| 117 | 6 | 243 | 256 |
| 131 | 6 | 206 | 240 |
| 237 | 6 | 211 | 211 |
| 240 | 6 | 210 | 210 |
| 241 | 6 | 116 | 166 |
| 242 | 6 | 218 | 218 |
| 245 | 6 | 177 | 281 |
| 294 | 6 | 102 | 167 |
| 295 | 6 | 148 | 151 |

Group 237 supplies a useful counterexample for the next check.
Paths 280, 819 and 1052 all lost the original wrong word on the
same blend. They cannot be treated as interchangeable guaranteed
reserves in that group. Scores at the ten witnesses do not bound
the scores elsewhere in their regions.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction)
from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_six604km test_seven604kl test_eight604kk test_rival604kj test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B six604km.py
~~~

Require 63 focused tests, the exact group census, integer exclusions
and independently ranked witnesses. The driver rebuilds the earlier
release-31 steps. It compares the sorted six-path sets with the
SHA-256 of the compact JSON array from [604kf](six604kf.py)
using the same membership function on the final list of groups.
The same check now covers all 130 sevens and 26 eights against
[604ke](seven604ke.py) and [604kd](eight604kd.py). Membership matched
directly in each case. The driver requires the simultaneous loss on
group 237 as a control. Stop on a changed identity even if counts
agree, or investigate if that control cannot be reproduced. Scores can
vary with solver version. Local checks reused the saved observations,
solved the remaining groups, ranked the ten witnesses and replayed
the classification. No additional receiver panel was run.

## Next check 604kn

Sindri · P0 I01 / R03. Test whether the original wrong word retains
at least six votes throughout every one of these 358 regions. Start
with paths 366, 1500, 748, 279, 288 and 845. Check all 25,418 strict
challenges on [release-31 endpoints](release604kh.py). Credit only
positive integer exclusions replayed on this domain. Where needed,
try 1448, 280, 819, 1052 and 904 and verify simultaneous losses with
disjoint pairs. Preserve any unresolved region. Keep lower vote
counts open and distinguish ties from strict correct wins.
