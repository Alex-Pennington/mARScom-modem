# 604kf · Six correct votes still force at least six for one wrong word

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**An outright correct win at release 30 would require at most five
correct votes.** This combines the [nine-vote ceiling](bound604kb-results.md),
the [nine](nine604kc-results.md), [eight](eight604kd-results.md) and
[seven](seven604ke-results.md) bounds and the six-vote check below.
One common vector of paired interpolation weights is allowed in
the frozen order. Every path must have a unique trellis winner.
One selected WID 0 wrong payload, no receiver change or rate claim.

[Plan](seven604ke-results.md#next-check-604kf) ·
[driver](six604kf.py) · [tests](test_six604kf.py)

## Complete six-path census

A set requires the six named paths to vote correctly, allowing
additional correct votes. Of 460 possible sets, 348 had witnesses
in larger regions. Among the other 112, 46 direct exclusions yielded
47 checked conflicts, removing another 56 sets by containment.
Ten new witnesses survived. The independent subset traversal retained
358 sixes, all 130 sevens, 26 eights and both nines. There are
647 possible fives, of which 598 inherit witnesses.

At each new witness both the original tally and a separate score
check covered every one of the 1,536 paths. All ten gave six correct
votes. The original wrong leader had 102–243 votes and the strongest
wrong word had 151–281. These are examples. They do not establish
a floor between sampled points.

## Lower bound over every blend

Start with the six specified paths. For every possible strict
challenger ask whether it can beat the original wrong word while
the named correct paths beat a fixed pool of rival words. This
relaxes the correct-word constraints. Only a positive integer lower
bound, independently replayed in wire order, removes a challenge.
Treat every other result as a possible loss. An unresolved linear
program cannot create a protected vote. Count each threatened path
once, regardless of how many challenges remain.

| Watched paths | Regions checked | Challenges | Regions still short |
|---|---:|---:|---:|
| 366, 1500, 279, 288, 1448, 845 | 358 | 25,418 | 50 |
| 280 | 50 | 2,100 | 24 |
| 1052 | 24 | 1,128 | 6 |
| 819 | 6 | 318 | 6 |
| 904 | 6 | 348 | 6 |

The first row has 1,634 new exclusions, 23,731 replayed exclusions
and 53 open challenges. Fifty involve 1448, two involve 1500, one
involves 845. The first ten paths alone certify six votes in 352
regions without requiring a joint calculation.

## Resolving the six remaining regions

A pair contributes one additional vote if neither path has already
been credited and no combination of their outstanding challenges
can hold together. Check the full Cartesian product. In a region
requiring two pairs the paths must be disjoint. Indices below are
zero-based in lexicographic order of the 358 feasible sets.

| Region | Additional vote or votes | Joint exclusions |
|---:|---|---:|
| 106 | 280 or 1448 | 3 |
| 109 | 748 throughout | 0 |
| 244 | 1052 or 1448 | 5 |
| 247 | 748 or 1448 | 1 |
| 318 | 819 or 845, plus 280 or 1500 | 3 |
| 356 | 819 or 1448 | 1 |

Use 748 only in 109 and 247. Its six alternatives per region
give 12 further checks. Only one remains possible, in 247.
The final proof uses 29,324 individual checks and 13 simultaneous
exclusions. The bound includes the possibility of a tied tally.
No assertion about a policy that discards tied paths.

## Why the extra path matters

Region 109 provides a control against treating the open challenges
as an artifact of the relaxation. In order 1448, 1052, 280, 819,
904, require alternative indices 0, 1, 0, 1, 1 from their remaining
lists. One common blend met those five strict defeats while all six
correct paths won. Its complete ranking was six correct, 165 for
the original leader and 258 for the strongest wrong word. Counting
only the first ten watched paths would miss the sixth guaranteed
vote there. In 247 the pair with 748 suffices without inferring
whether five losses on the original paths can coexist.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction).
Run from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B six604kf.py
~~~

Require 23 tests including the last-spare guard added in 604kg,
the census above, all ten rankings, every row of
the two tables and no open joint condition in the proof. The public
driver builds the earlier evidence. Local work used retained inputs
and proof records. Solver choice may affect representative scores
and exclusion reuse. Any altered coverage needs investigation.

## Next check 604kg

Sindri · P0 I01 / R03. Check tallies two through five using every
set still possible after the integer exclusions. Treat unevaluated
feasibility conservatively. For each tally require at least that
many votes for the same rival, using disjoint pairs where necessary,
or identify the exact unprotected conditions. No extrapolation to
later releases. Preserve all existing paired controls.
