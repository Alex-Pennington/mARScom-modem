# 604kw · Six correct votes still cannot win outright at release 32

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**All 358 six-path groups retain at least six votes for the original
wrong word.** A strict correct lead would therefore need five or
fewer votes. The [previous bounds](floor604ku-results.md) cover
seven through the maximum of nine. This is one wrong EOM payload
with shared paired weights, the frozen order and unique winners on
each path. A tie blocks a strict win. No receiver change or delivery
gain. Lower tallies are open.

[Plan](six604kv-results.md#next-check-604kw) · [driver](floor604kw.py) ·
[tests](test_floor604kw.py) · [proof replay](challenge604jl.py) ·
[reserve accounting](six604kf.py) · [previous domain](floor604kn-results.md)

## Protect six votes

The original wrong word is fixed before the search. Start with
366, 1500, 748, 279, 288 and 845. For each group require at least
its six named paths to vote for the correct word. Count an original
vote only if every possible strict challenge on its path has an
integer exclusion on the unrestricted domain. Replay inherited
proofs on the actual group. Each threatened path can cost one vote
even with many challenges. Count all such paths as lost together.

| Stage | Groups | Checks | New exclusions | Replayed | Unprotected | Groups short by 1 / 2 / 3 |
|---|---:|---:|---:|---:|---:|---|
| First six | 358 | 62,650 | 3,985 | 58,275 | 390 | 296 / 3 / 1 |
| 1448 | 300 | 28,800 | 1,311 | 27,442 | 47 | 47 / 1 / 1 |
| 280 | 49 | 10,192 | 913 | 9,248 | 31 | 19 / 1 / 1 |
| 819 | 21 | 7,056 | 886 | 6,149 | 21 | 3 / 0 / 1 |
| 1052 | 4 | 1,704 | 451 | 1,240 | 13 | 2 / 1 / 0 |
| 904 | 3 | 1,740 | 1,184 | 526 | 30 | 2 / 1 / 0 |
| Total | | 112,142 | 8,730 | 102,880 | 532 | |

Only three groups still need votes. In 238 and 244 the only
remaining challenges on 748 and 1448 cannot both succeed. Group
318 needs two votes. There are two joint exclusions on 1500 with
845, and two more on 280 with 819. All six joint checks passed on
the full interval. Each disjoint pair contributes one uncredited
vote. No pair assumes away simultaneous losses on the seven subsets
of group 125, the 28 subsets of group 15 or group 237. The restricted
proofs in 604kv supply no votes. The [group 120 upper control](six604kv-results.md)
now checks the seventh correct path, 1315, by identity.

## What digit 24 changes

Match all 25,418 earlier first-stage conditions by group, path and
challenger. Of 429 previously unprotected, 385 remain unprotected.
The other 44 now have proofs that also replay on the earlier domain.
Four earlier exclusions no longer follow from the first screen.
One new condition also survives. These five were then solved with
full correct-path comparisons. Three have integer exclusions,
including the new challenger. The six-vote bound takes no credit
for that refinement.

On the other two, challenger 6 on path 1500 beats the original wrong
word. It is the same word as challenger 3 at release 31. All indices
are zero based. Check the challenger margin in transmitted order,
rank all 1,536 paths and independently verify every winning score.
Reset only digit 24 to raw in each witness. Its integer weight below
has denominator 268,435,456.

| Group | Weight numerator | Correct | Original wrong | Strongest wrong | Named correct paths changed |
|---:|---:|---:|---:|---:|---|
| 289 | 208,864,532 | 6 | 68 | 411 | None |
| 289 | 0 | 6 | 96 | 425 | Lose 253, add 1049 |
| 318 | 57,251,036 | 6 | 65 | 324 | None |
| 318 | 0 | 5 | 70 | 326 | Lose 253 |

Path 1500 returns to the original wrong word in both controls.
Group 289 at zero becomes group 348. Equal counts hide a change
in which paths are correct.

## A minimal set blocking this challenger

Requiring 433, 974 and 1049 to be correct prevents challenger 6
on 1500 from beating the original word, even without 1315 or the
other two paths in group 348. The exclusion uses just those three
correct paths and 1500. Every single deletion permits the challenge.

| Dropped path | Witness | Correct | Original wrong | Strongest wrong |
|---:|---|---:|---:|---:|
| 433 | Group 318 | 6 | 65 | 324 |
| 974 | 433, 644, 1049, 1315 | 4 | 44 | 535 |
| 1049 | Group 289 | 6 | 68 | 411 |

This establishes inclusion minimality for that challenger. Other
challengers and other sets can behave differently. All examples
are selected using known truth and still favor a wrong word.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction)
from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_floor604kw test_six604kv test_floor604ku test_seven604kt test_eight604ks test_rival604kr test_ceiling604kq test_release604kp test_lower604ko test_challenge604jl test_small604jr test_guard604jq test_floor604kn test_six604km test_seven604kl test_eight604kk test_rival604kj test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B floor604kw.py
~~~

Require 145 focused tests, full membership, all six joint exclusions,
complete matched coverage, both paired switches and all three deletion
controls. The driver rebuilds both releases from the same input.
Local validation used retained observations and prior records, new
release-32 solves, integer replay and independent ranking. Direct
versus reused counts can depend on solver choices.

## Next check 604kx

Sindri · P0 I01 / R03. Start the lower tallies with two correct
votes at release 32. Enumerate all surviving pairs, test 366 and
1500, then require distinct backup votes for simultaneous losses.
Keep the 1500 word identity and test reserve failures against all
remaining challengers. Do not import a restricted exclusion. Rank
joint counterexamples and retain every unresolved pair. Then
advance to three through five.
