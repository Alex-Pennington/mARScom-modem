# 604ki · Exactly two groups attain nine correct votes at release 31

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**The correct word cannot get a tenth vote anywhere in this domain.**
The same [two groups](rival604jw-results.md) reach nine. Whether a
wrong word must match or exceed that tally remains open at this release.

[Plan and individual checks](release604kh-results.md#next-check-604ki)
· [driver](ceiling604ki.py) · [tests](test_ceiling604ki.py)
· [integer support and enumeration](bound604kb.py)

## Two checks on the ceiling

The [digit 34 check](release604kh-results.md) retained exactly 26
individually reachable paths. Its 33 conflicts prevent adding a path
to either known group. A different group might still attain ten.

Start from all 26 paths. Each checked conflict forces at least one
member out of any feasible set. Branch on every such omission and
try a largest remaining set, stopping on a witness, an unresolved
trial or the 256-trial budget. Keep the release-31 endpoints for
both the original integer proof and every reduction to fewer terms.
The release-30 domain remains the default for earlier diagnostics.

All 124 trials above nine gave exclusions, yielding 209 more
conflicts. A separate traversal from the empty set using all 242
conflicts left zero groups of ten or more and 162 possible nines.
Both earlier witnesses remain attainable by setting the new pair to
the raw endpoint. No new signal generation was needed.

Among the other 160 groups, 47 direct exclusions produced 51 more
conflicts and eliminated the other 113 groups by containment. A
second traversal using all 293 distinct conflicts left exactly the
two known nines and 120 possible eights. The latter is an upper
bound. Counts of untested eights across releases depend on the
conflicts established so far and cannot measure lost recoveries.

These results concern one selected correct-endpoint error under
a shared blend, the frozen digit order and unique trellis winners
on all 1,536 paths. No claim about other cases or delivery rates.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction).
From this directory run the following.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B ceiling604ki.py
~~~

Require 36 focused tests, both counts above and zero open trials.
The driver builds its inputs and solves all obligations. Local
validation used retained observations, solved the 171 new trials
and replayed all proofs through the driver. Different support
counts require investigation even if the final ceiling agrees.

## Next check 604kj

Sindri · P0 I01 / R03. Test both nine-vote regions against paths
366, 1500, 748, 279, 288, 845, 1448, 280 and 819. Check all 822
conditions from the new lists. For each potential loss, require a
distinct protected replacement per concurrent loss or retain the
exact gap. A successful nine-vote check leaves lower tallies open.
