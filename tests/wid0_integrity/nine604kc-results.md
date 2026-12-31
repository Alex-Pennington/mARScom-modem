# 604kc · Both nine-vote regions still retain a rival

December 30 · Sindri · preliminary · P0 I01 / R03 · 40126412/8.

**An outright correct win at release 30 would need at most eight
votes.** Only the two previous sets attain the nine-vote maximum.
In either region, a single wrong payload must have at least nine
votes. This assumes one common vector of paired weights and unique
trellis winners on all 1,536 paths. It leaves lower tallies open.

[Plan](bound604kb-results.md#next-check-604kc) · [driver](nine604kc.py)
· [tests](test_nine604kc.py) · [integer checks](guard604jq.py)

## Two surviving sets

Of the 141 possible nines, the two [earlier witnesses](rival604jw-results.md)
remain available because the previous mask is nested. Among the
remaining 139, 44 direct integer exclusions eliminate another 95
by containment. Each smaller support is checked again by summing
its own terms. Enumeration from the empty set leaves just the two
known nines, 142 possible eights and no larger set. No new nine
required a full tally.

## Same rival despite more challengers

Rebuild the independent challenger list for each of the nine
watched paths on the new domain. Their counts in order are
1, 11, 8, 53, 25, 5, 42, 21 and 6. The total rose from 37 per
region to 172. Of 344 conditions, 338 direct and four reused
exclusions left two possible losses. The fourth challenger on
748 can beat the original wrong word in either region.

Under each loss, check all 58 possible strict defeats of the
same wrong word on path 904. All 116 joint conditions were
excluded. Thus eight watched votes remain and either 748 or 904
supplies the ninth. This conditional result does not estimate
how often the receiver produces a wrong payload.

## Reproduction

From the [604jo environment](sensitivity604jo-results.md#reproduction)
run in this directory

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_nine604kc test_bound604kb test_nested604ka test_guard604jq
python3 -B nine604kc.py
~~~

Require 13 tests, both sets, 344 first checks and 116 joint
exclusions. Local work reused the prior masks and bounds and
replayed the new exclusions against the driver. Solver-dependent
pruning counts are checked for the pinned environment.

## Next check 604kd

Sindri · P0 I01 / R03. Classify the 142 possible eights. Begin
with the 18 inherited subsets. Rank all new witnesses on every
path and check the rival floor. Account for concurrent losses
with distinct substitutes. Require full coverage or enumerate
the unresolved conditions. Do not infer a general win or loss
from the nine-vote result.
