# 604kl · Seven correct votes still force seven for a wrong word

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**At release 31 a strict correct lead would need six votes or fewer.**
This combines the [maximum](ceiling604ki-results.md),
[nine-vote](rival604kj-results.md) and [eight-vote](eight604kk-results.md)
checks with the seven-vote result below. One selected wrong EOM
payload, the frozen digit order, shared paired weights and unique
per-path winners. No receiver change or measured delivery gain.

[Plan](eight604kk-results.md#next-check-604kl) ·
[driver](seven604kl.py) · [tests](test_seven604kl.py) ·
[integer checks](six604kf.py)

## Seven correct paths

A group requires the listed paths to select the correct word.
It may also include blends that get further paths right.
Of 215 possibilities, 124 inherit witnesses from the 26 feasible
eights. For the other 91, 48 direct exclusions produced 50 integer
conflicts. These removed another 37 groups by containment. Six
additional groups have witnesses. Recounting from the empty set
retained exactly the two nines, 26 eights, 130 sevens and at most
446 sixes. The sixes still need classification.

As at [release 30](seven604ke-results.md), there are 130 feasible
sevens. The [nested endpoint](release604kh-results.md) preserves all
prior groups. Membership at seven therefore did not change.
Releasing a digit can still change the competing votes.

Each new example was scored on all 1,536 paths with independent
winner checks. Group indices start at zero in sorted feasible order.

| Group | Correct | Original wrong leader | Strongest wrong word |
|---|---:|---:|---:|
| 0 | 7 | 107 | 332 |
| 46 | 7 | 131 | 306 |
| 49 | 7 | 280 | 280 |
| 100 | 7 | 157 | 302 |
| 101 | 7 | 176 | 176 |
| 122 | 7 | 173 | 227 |

## Conservative vote count

Check paths 366, 1500, 748, 279, 288, 845 and 1448. Relax the
correct-win constraints to a fixed pool. An integer exclusion
in this larger domain protects against the corresponding challenge.
Count any remaining challenge as a possible loss even without
a feasible witness. Multiple challengers on one path cost one
vote. Different threatened paths each require separate coverage.
Credit a spare only where it is protected against every strict
challenger and was never credited before.

| Stage | Groups checked | Conditions | Direct exclusions | Reused after replay | Possible challenges | Groups short by one / two |
|---|---:|---:|---:|---:|---:|---:|
| First seven | 130 | 17,550 | 1,752 | 15,640 | 158 | 103 / 14 |
| 280 | 117 | 9,711 | 1,230 | 8,467 | 14 | 13 / 4 |
| 819 | 17 | 3,281 | 292 | 2,957 | 32 | 7 / 1 |
| 1052 | 8 | 1,880 | 813 | 1,057 | 10 | 3 / 1 |
| 904 | 4 | 1,132 | 622 | 477 | 33 | 3 / 1 |
| Total | | 33,554 | 4,709 | 28,598 | 247 | |

In the first stage the 158 challenges affect only paths 748
and 1448. Replacement paths need their own checks. For example,
the control for group 101 loses both 819 and 1052. Earlier
eight-vote group 15 shows that 748 and 1448 can fall together.

## Four unresolved groups after individual checks

Only use pairs of still uncredited paths. For each pair, exclude
the full product of the remaining strict challenges. Then at
least one member must retain the original wrong word. Two pairs
must share no member if both count in the same group.

| Group | Paths | Required joint exclusions | Extra guaranteed votes |
|---|---|---:|---:|
| 48 | 1448 and 280 | 1 × 2 | 1 |
| 50 | 1448 and 1052 | 1 × 2 | 1 |
| 101 | 748 and 280 | 1 × 1 | 1 |
| 102 | 748 and 1448, then 280 and 1052 | 1 × 1 plus 2 × 2 | 2 |

All ten joint exclusions passed integer replay. In group 102 five
votes were already protected. The two disjoint pairs bring this
to seven. No seven-vote region remains unresolved.

## Simultaneous loss across groups

The [eight-vote control](eight604kk-results.md) for group 15 shows
that 748 and 1448 can lose together. Four paths in seven-vote group
102 are outside eight-vote group 15. The blend in that control
therefore does not meet group 102's requirements. This observation
checks consistency. The joint exclusion supplies the proof.

The same control must work in **every** seven-path subset of group
15. In sorted order these groups are 57, 59, 61, 65, 74, 83, 93 and
107. On each, both exact challengers remain open. The driver now
rejects a missing subset, a missing challenger or use of this pair
to protect a vote in one of these groups.

## Independent test controls

The small analytic test fixes a two-word comparison. The first
path needs a weighted mean below 1/4. The second initially needs
a mean above 3/4. Replaying a proof on unchanged endpoints works.
Changing the second comparison to allow values above 1/8 creates
overlap, and the old proof must fail. A boundary with zero margin
also receives no credit. These check the proof machinery only.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction)
from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_seven604kl test_eight604kk test_rival604kj test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B seven604kl.py
~~~

Require 58 focused tests, the group census and deficits above,
complete pair coverage and ten verified joint exclusions. Stop on
a coverage change or an unresolved joint condition. Scores and
reuse counts can depend on solver version. The driver rebuilds
the preceding evidence. Local checks used retained observations,
ranked the six new examples and replayed the integer proofs.

## Next check 604km

Sindri · P0 I01 / R03. Classify the 446 possible six-path sets
before extending the rival bound. Inherit only subsets of verified
sevens. Require an integer exclusion or a fully ranked witness
for every other set still possible. Cross-check the surviving
sets by identity and check for newly reachable sixes relative to
release 30. Keep feasibility separate from the vote floor.
