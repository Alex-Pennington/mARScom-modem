# 604kd · At eight correct votes the wrong word retains at least eight

December 30 · Sindri · preliminary · P0 I01 / R03 · 40126412/8.

**An outright correct win would need seven votes or fewer.** Of
142 possible eight-path requirements at release 30, 26 are
feasible. All 26 force at least eight votes for the original
wrong word. [604kc](nine604kc-results.md) covers nine separately.
The result requires one common paired blend, the frozen release
order and unique trellis winners on every path.

[Plan](nine604kc-results.md#next-check-604kd) · [driver](eight604kd.py)
· [tests](test_eight604kd.py)

## Which sets occur

Eighteen requirements are inherited as subsets of the two nines.
Requiring eight named paths allows additional correct votes.
Of the remaining 124, 43 direct integer exclusions eliminate a
further 73 by containment. Eight new witnesses received a complete
1,536-path ranking and an independent check of each winning score.
Their correct tallies were eight. The strongest wrong tally ranged
from 224 to 333. These representative scores do not by themselves
bound the whole region. The independent subset count leaves
229 possible sevens.

## Which votes are protected

Take the first eight watched paths from [604kc](nine604kc.py).
Each set has 166 strict challenges. Of 4,316 conditions, 1,597
had fresh exclusions, 2,707 reused exclusions after scalar replay
and 12 remained possible. These 12 affect just one watched path
in each of three regions.

| Set index, zero-based | Threatened path | Possible challengers | Protected substitute |
|---:|---:|---:|---:|
| 11 | 819 | 4 | 748 |
| 12 | 819 | 7 | 748 |
| 15 | 1448 | 1 | 1052 |

The substitute must keep its vote throughout the specified region,
even without conditioning on the threatened vote falling. Of 18
challenges on 748 across these sets, only one in set 15 survives.
All 47 challenges on 1052 fail there. Each substitute is outside
the watched paths and the named correct paths. Several challengers
on one path can only displace one vote. Thus the seven remaining
watched votes and the substitute suffice in each affected set.

## Reproduction

Use the [604jo setup](sensitivity604jo-results.md#reproduction)
and run in this directory

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B eight604kd.py
~~~

Require 13 tests, all 26 requirements, 4,316 first and 65
substitute checks. Local work reused the previous bounds and
verified new witnesses, scalar exclusions and substitute coverage.
Solver choices can affect representative scores and proof reuse.
No receiver or measured delivery change.

## Next check 604ke

Sindri · P0 I01 / R03. Classify the remaining seven-path
requirements, reusing subsets of the 26 eights. Rank new strict
witnesses. Check inexpensive alternative votes before testing
large challenger lists. Require seven retained votes for the same
rival or name the open regions. Do not infer a lower-tally result
from the eight or nine vote bounds.
