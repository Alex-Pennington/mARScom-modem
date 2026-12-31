# 604kt · Removing one correct path still protects 1448 at high weight

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**All eight seven-path subsets of group 15 retain the original
wrong vote on 1448 when digit 24 has weight at least 1/4.**
At zero, all eight admit a simultaneous loss on 748 and 1448.
The [same ranked blend](eight604ks-results.md) establishes that
second result for every subset. The subsets overlap. These are
conditions on one stored wrong EOM payload, with the frozen order,
shared paired weights and unique per-path winners. No delivery gain.

[Plan](eight604ks-results.md#next-check-604kt) · [driver](seven604kt.py) ·
[tests](test_seven604kt.py) · [integer replay](challenge604jl.py)

## Seven correct paths

The 218 candidate groups include 124 subsets of already witnessed
eights. Of the other 94 groups, 49 direct exclusions gave 51
supports and removed another 39 groups by containment. The six
remaining witnesses were ranked on all 1,536 paths and checked
by a second scorer.

| Group | Correct | Original wrong word | Strongest wrong word | Watched losses |
|---|---:|---:|---:|---|
| 0 | 7 | 107 | 332 | 748 |
| 46 | 7 | 131 | 306 | 748 |
| 49 | 7 | 280 | 280 | None |
| 100 | 7 | 157 | 302 | 748 |
| 101 | 7 | 176 | 176 | 819 and 1052 |
| 122 | 7 | 173 | 227 | None |

The 130 feasible sevens match [the prior membership](six604km.py).
Groups are numbered from zero in sorted order. Group 101 again
shows why 819 and 1052 cannot be treated as universal replacements.
The 444 surviving six-path groups are an upper bound only. Counts of
survivors can vary with proof strength before full classification.

## Check the omitted path

The parent set is 125, 253, 407, 547, 644, 873, 974 and 1315.
Its seven-path projections are groups 57, 59, 61, 65, 74, 83, 93
and 107. A group requires at least the named correct paths. The
parent control at physical weight 1/4 also witnesses feasibility
of every projection there. None of the eight conditions is empty.

With digit 24 restricted to [1/4, 1], regenerate every strict
challenge on 1448. Check all 96 words in each projection. Of the
768 exclusions, 330 were direct and 438 reused after replay in
integer wire order. No proof uses the omitted path. The smallest
observed correct-path supports for the 96 words used one path in
34 cases, two in 61 and three in one. These are observed sizes,
without a minimality claim.

Dropping two paths leaves 28 six-path subsets. The same supports
cover 2,354 of 2,688 conditions by containment. The remaining 334
across 13 subsets need new evidence. They establish no displacement.
Keep the restricted proofs out of the full-domain tally check.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction)
from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_seven604kt test_eight604ks test_rival604kr test_ceiling604kq test_release604kp test_lower604ko test_challenge604jl test_small604jr test_guard604jq test_floor604kn test_six604km test_seven604kl test_eight604kk test_rival604kj test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B seven604kt.py
~~~

Require 126 focused tests, both membership checks, the reserve loss
on group 101, all eight projections, all 768 exclusions and no ties.
The support and containment counts can vary with solver version.
Local checks used retained inputs, new solves, scoring and independent
proof replay. The public entry point regenerates the starting evidence.

## Next check 604ku

Sindri · P0 I01 / R03. Test the unrestricted seven-vote floor across
all 130 groups. Charge one loss per threatened path even if several
words can move it. Require seven distinct retained votes for one
wrong word or isolate every unresolved group. Test simultaneous
losses explicitly, preserving group 101 and all eight projections
as negative controls. Leave the 334 restricted conditions for the
six-vote investigation. No inference yet about lower tallies.
