# 604kv · Dropping two correct paths can expose the wrong vote on 1448

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

At release 32, three of 28 six-path subsets of group 15 allow
**both 748 and 1448 to move away from the original wrong word**
at digit 24 weight 1/4. All eight seven-path subsets protect 1448
at that weight. A different wrong word still wins each new control.
This is one stored wrong EOM payload with shared paired weights,
the frozen digit order and unique per-path winners. No receiver
change, delivery gain or estimate of frequency.

[Plan](floor604ku-results.md#next-check-604kv) · [driver](six604kv.py) ·
[tests](test_six604kv.py) · [projection proofs](seven604kt.py) ·
[wire replay](challenge604jl.py) · [ranking](rival604kj.py)

## Unrestricted six-path groups

A group requires **at least** the named correct paths. Of 444
possibilities, 348 inherit witnesses from sevens. The 49 direct
exclusions give 52 supports and remove another 37 groups. Ten
additional witnesses were ranked on all 1,536 paths with a second
score check. The 358 feasible groups match [release 31](six604km-results.md)
by identity. The 649 remaining five-path candidates are an upper
bound. Group numbers start at zero in sorted feasible order.

| Group | Correct | Original wrong | Strongest wrong | Watched paths lost |
|---:|---:|---:|---:|---|
| 0 | 6 | 139 | 237 | 748 |
| 117 | 6 | 243 | 256 | None |
| 131 | 6 | 206 | 240 | None |
| 237 | 6 | 208 | 208 | 280, 819, 1052 |
| 240 | 6 | 210 | 210 | None |
| 241 | 6 | 116 | 166 | 748 |
| 242 | 6 | 218 | 218 | None |
| 245 | 6 | 177 | 281 | 819 |
| 294 | 6 | 102 | 167 | 748 |
| 295 | 6 | 155 | 155 | 748 |

The [group 125 control](floor604ku-results.md) with seven correct
paths and simultaneous losses on 748, 1448 and 280 applies to
groups 313, 314, 316, 318, 321, 330 and 356. Each requires six of
those seven paths. These projections reuse one witness. No vote
floor follows from scoring individual blends.

## Separate check on digit 24 at or above one quarter

Recheck all 96 possible challenges on 1448 for each of the 28
subsets of [group 15](seven604kt-results.md). Of 2,688 conditions,
2,354 inherited proofs replay in integer wire order on the smaller
sets. The other 334 conditions span 13 sets. Of these, 319 have
direct exclusions, 12 reuse checked supports and three have fully
ranked witnesses. Each witness uses challenger 35. The independent
margin check maps wire position i to trellis position 51i modulo
80. Beating the original word suffices to displace it.

The table reports correct / original wrong / strongest wrong votes.
Weights are in 64ths. At 16 and at the lower bound, 748 and 1448
both lose. For **every weight from the upper bound through 1**,
the last challenge is excluded too. The control in the last column
requires only the named correct paths at the upper bound. Path 1448
remains with the original word. Group 120 also has correct path 1315
there. The named six and 1315 are the entire correct set. Group 314 still loses 748.

| Group | Omitted paths | At 16 | Lower | At lower | Upper | Control at upper |
|---:|---|---|---:|---|---:|---|
| 120 | 873, 1315 | 6 / 95 / 336 | 20 | 6 / 90 / 329 | 21 | 7 / 173 / 235 |
| 171 | 407, 873 | 6 / 92 / 291 | 20 | 6 / 93 / 289 | 21 | 6 / 155 / 266 |
| 314 | 125, 407 | 6 / 65 / 273 | 31 | 6 / 52 / 209 | 32 | 6 / 99 / 295 |

The other weights can change between controls. These brackets leave
the intervening intervals open. No restricted proof goes into the
unrestricted vote count.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction)
from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_six604kv test_floor604ku test_seven604kt test_eight604ks test_rival604kr test_ceiling604kq test_release604kp test_lower604ko test_challenge604jl test_small604jr test_guard604jq test_floor604kn test_six604km test_seven604kl test_eight604kk test_rival604kj test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B six604kv.py
~~~

Require 138 focused tests, identical membership, complete coverage,
three quarter-weight displacements, all three lower witnesses,
upper exclusions and nonempty upper controls. The driver regenerates
the earlier observations. Local validation used retained observations,
new solves, independent scoring and certificate replay. Solver choices
can change support reuse and individual witnesses. The driver checks
the bracket endpoints directly without repeating exploratory bisection.

## Next check 604kw

Sindri · P0 I01 / R03. Test whether all 358 groups retain six votes
for the original wrong word across the unrestricted domain. Allow
every unresolved challenge to cost its path. Use only disjoint
reserves with full exclusion coverage. Preserve group 237, all seven
projections of 125 and all 28 of group 15. Rank any counterexamples.
A deficit alone leaves the case open. Lower tallies remain unresolved.
