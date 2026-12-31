# 604ky · Three backup votes can fail in pairs but cannot all fail together

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**All 534 possible three-path groups retain at least three votes
for the original wrong word.** Only four and five correct votes
remain open for a strict correct lead at release 32. This covers
one selected wrong EOM payload, the frozen order, one shared
vector of paired weights and unique path winners. A tie blocks a
strict lead. No production change or measured delivery gain.

[Plan and lower counts](two604kx-results.md) · [six to nine](floor604kw-results.md) ·
[driver](three604ky.py) · [tests](test_three604ky.py) ·
[integer replay](challenge604jl.py) · [disjoint votes](six604kf.py)

## Why pair tests can miss a guaranteed vote

Group 439 requires paths 547, 1049 and 1315 to be correct. Path
279 is protected. One of 366 and 845 must also retain the original
wrong word. The [group 178 controls](two604kx-results.md) already
show why we cannot assume 366 and 1500 stay put. Both can lose
together with 748, 1448 and 819.

To find the third vote, consider paths 288, 819 and 296. After
individual exclusions, their respective challenger indices are
11, 322 and the five indices 115, 170, 324, 434, 666. Each list
uses the release-32 order, starting at zero. Four of the five on
296 cannot coincide with the loss on 288. Test the remaining
combination and all its pairs.

| Simultaneous challenges by path and index | Correct | Original wrong | Strongest wrong |
|---|---:|---:|---:|
| 288 (11) and 819 (322) | 3 | 15 | 326 |
| 288 (11) and 296 (666) | 3 | 17 | 278 |
| 819 (322) and 296 (666) | 4 | 64 | 448 |
| 288 (11), 819 (322) and 296 (666) | Excluded | — | — |
| 288 (11), 819 (322) and 1052 (95) | 3 | 12 | 329 |

An eight-term integer exclusion prevents all three losses in the
fourth row, even with path 547 omitted from the requirements.
That proves one vote among 288, 819 and 296. The four-vote example
in the third row adds correct path 644. The last row rejects the
alternative using 1052. Individual examples can use different
weights. No two-way exclusion is assumed for the three remaining
challenges.

## Coverage across all groups

Start with 366, 1500 and 279. Charge each path once if any possible
challenge lacks an integer exclusion. Recheck every reused proof
on the current group and full domain. Add a reserve vote only when
all its challenges are excluded. Group membership requires **at
least** the named paths. The upper list may contain impossible groups.

| Stage | Groups | Checks | Direct | Replayed | Unprotected |
|---|---:|---:|---:|---:|---:|
| First three | 534 | 26,700 | 388 | 26,142 | 170 |
| 288 | 73 | 2,336 | 199 | 2,124 | 13 |
| 845 | 15 | 1,245 | 199 | 1,022 | 24 |
| 748 | 15 | 150 | 18 | 93 | 39 |
| 1448 | 15 | 1,440 | 390 | 1,016 | 34 |
| 280 | 15 | 3,120 | 1,145 | 1,873 | 102 |
| 819 | 3 | 1,008 | 106 | 898 | 4 |
| 1052 | 3 | 1,278 | 441 | 832 | 5 |
| 296 | 3 | 2,568 | 1,708 | 845 | 15 |
| Total | | 39,845 | 4,594 | 34,845 | 406 |

After 280, fourteen groups lack one vote and group 439 lacks two.
The first 17 joint exclusions supply 13 votes, one in each group
below. No path already credited individually is used in a pair.

| Pair | Groups |
|---|---|
| 366 and 845 | 416, 418, 434, 437, 439, 494, 526 |
| 1500 and 288 | 73, 144, 145 |
| 1500 and 748 | 174, 269 |
| 288 and 845 | 257 |

Groups 198 and 201 still need one vote each. On **each** group,
every one of the 15 pairs among 288, 845, 748, 1448, 280 and
1500 can lose together. This does not establish a six-way loss.
Using 819 with 288 instead works in both groups. Three joint
exclusions cover the remaining combinations. Group 439 uses the
three-path argument above for its final vote.

## Controls and reproduction

The 42 selected joint counterexamples include the 30 pair
failures on 198 and 201. Of these 42 conditions, 35 have exactly
three correct paths in the ranked example and seven have four. The latter include
three with 253, 547, 1049, 1315 and four with 253, 547, 644, 1315.
These conditions overlap. Some share a blend. Check the margins in
wire order and rank all 1,536 winners with a second scorer.
The driver also checks 13 pairs and two triples for group 439,
including the rejected 1052 replacement.

Use the [604jo environment](sensitivity604jo-results.md#reproduction)
from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_three604ky test_two604kx test_floor604kw test_six604kv test_floor604ku test_seven604kt test_eight604ks test_rival604kr test_ceiling604kq test_release604kp test_lower604ko test_challenge604jl test_small604jr test_guard604jq test_floor604kn test_six604km test_seven604kl test_eight604kk test_rival604kj test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B three604ky.py
~~~

Require 159 focused tests, complete survivor and vote accounting,
the ranked pair failures, the 1052 control and integer exclusion
of the final triple. Local validation used stored observations,
new solves, proof replay and independent ranking. The public
driver rebuilds the inputs. Solver choices can affect observed
blends and proof reuse.

## Next check 604kz

Sindri · P0 I01 / R03. Bound the 772 possible four-path groups,
starting with 366, 1500, 279 and 288. Preserve all three observed
four-path sets above, including the joint loss on 819 and 296.
Count only disjoint votes. Test higher-order losses where pairs
fail. Require four protected votes per group or record exact
residuals. The 649 possible five-path groups remain separate.
