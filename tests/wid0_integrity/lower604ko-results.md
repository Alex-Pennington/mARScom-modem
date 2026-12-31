# 604ko · No strict correct plurality through release 31

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**Even with the correct word known, no choice of these shared weights
makes it the sole vote leader.** The [six-vote check](floor604kn-results.md)
and earlier bounds cover six through nine. Nine is the maximum.
The checks below cover two through five. With at most one correct vote,
some wrong word must at least tie it among 1,536 unique path winners.

This rules out an explanation of this one wrong EOM payload based
solely on a poor choice of the shared weights through the first
31 strict digits and four ties in the frozen order. Other orders,
path-dependent weights, tied path decisions and later releases
remain open. No new receiver, delivery-rate estimate or field claim.

[Plan](floor604kn-results.md#next-check-604ko) · [driver](lower604ko.py)
· [tests](test_lower604ko.py) · [wire replay](challenge604jl.py)

## A backup that fails

At [release 30](lower604kg-results.md) path 296 covered challenger
3 on path 1500 for the correct group (547, 1049, 1315). This group
is now number 439 in sorted order. Digit 34 changed the possibilities.
There are now 512 strict challengers on 296, up from 117.

Require the three named paths to be correct and challenger 3 to
beat the original wrong leader on 1500. In separate blends, either
of two potential reserves can also lose. Each row was ranked on all
1,536 paths and independently checked for the same three correct
paths and unique winners. All indices start at zero.

| Other path lost | Challenger | Correct votes | Original wrong leader | Strongest wrong |
|---|---:|---:|---:|---:|
| 288 | 4 | 3 | 11 | 346 |
| 296 | 411 | 3 | 15 | 319 |

## Why one reserve still holds

Under this challenge on 1500, the paired exclusions cover 14 of
15 challengers on 288 and 511 of 512 on 296. The table gives the
only surviving challenger on each. Requiring **both** together with
the defeat on 1500 yielded a seven-term integer exclusion. Its
weighted score differences were recomputed independently in wire
order on the release-31 endpoints. At least one of the two reserves
must therefore retain the original wrong word.

The driver checks that path 279 is already protected. If 366 loses, path 845 covers it.
The other threats on 1500, indices 2 and 4, have complete coverage
on 296 and 288 respectively. Neither allocation uses 845. Different
challengers on 1500 represent the loss of a single vote. This gives
three votes for the original wrong word even with multiple losses.

## Coverage

Enumerate all subsets that survive the previous integer exclusions.
This includes regions that might be infeasible. The first n paths
of 366, 1500, 279, 288, 845 supply the starting votes for each
group of size n. For every possible displacement still open after
individual checks, enumerate every challenger on the proposed
reserve. Distinct watched paths must use disjoint reserves within
a group. The driver checks both allocations for group 439.

| Size | Groups | Individual checks | Open challenges | Affected groups | Pair checks |
|---|---:|---:|---:|---:|---:|
| 2 | 184 | 1,104 | 70 | 33 | 950 |
| 3 | 534 | 9,612 | 76 | 44 | 5,047 |
| 4 | 776 | 25,608 | 63 | 45 | 5,607 |
| 5 | 652 | 40,424 | 24 | 16 | 4,205 |
| Total | 2,146 | 76,748 | 233 | 138 | 15,809 |

All 76,515 individual exclusions and 15,807 pair exclusions use
positive integer bounds. The two pair witnesses above require one
additional triple exclusion. No case remains unresolved in this
domain. These are constraints on a single observation, not draws
for a statistical test.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction)
from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_lower604ko test_challenge604jl test_small604jr test_guard604jq test_floor604kn test_six604km test_seven604kl test_eight604kk test_rival604kj test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B lower604ko.py
~~~

Require 89 focused tests, the coverage table, verified exclusions,
the two separate losses and an excluded triple. The analytic control
uses x > 0.7, y > 0.7 and x + y < 1.2. Each pair can coexist. Raising
the sum limit to 1.8 admits all three and must invalidate the old proof.
A zero margin also gets no credit.

The public driver regenerates prior evidence and solves the frozen
allocations directly. Local validation used retained observations,
replayed applicable proof terms including every selected pair
exclusion, independently ranked the two blends and solved the triple
again in reversed reserve order. Solver versions can change the
example scores and proof lengths. Treat any failed check as unresolved.

## Next check 604kp

Sindri · P0 I01 / R03. Free digit 24 after digit 34. First establish
nesting at one common endpoint on both positions for every path.
Compare individual paired access and independent-bit upper bounds.
Try every single-path extension of the two known nine-vote groups.
Require an integer exclusion or an independently ranked witness.
Keep a global ceiling and the new rival counts separate. The
[one-digit sensitivity test](sensitivity604jo-results.md) started
from release 27 and does not cover this cumulative change.
