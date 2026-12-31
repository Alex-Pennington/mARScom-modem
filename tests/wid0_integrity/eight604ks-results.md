# 604ks · The correct word cannot take a strict lead with eight votes

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**At release 32 a strict correct lead would require seven votes or
fewer.** One wrong word retains at least eight votes whenever eight
paths select the correct word. [604kr](rival604kr-results.md) covers
both nines. This result concerns a single stored wrong EOM payload,
the frozen order, shared paired weights and unique per-path winners.
The controls use the known target. No receiver or delivery-rate claim.

[Plan](rival604kr-results.md#next-check-604ks) · [driver](eight604ks.py) ·
[tests](test_eight604ks.py) · [release-31 comparison](eight604kk-results.md)

## Which groups are possible?

Of the 124 possible eights from [604kq](ceiling604kq-results.md),
18 are subsets of the two verified nines. The other 106 yielded
40 direct exclusions with 46 supports, 58 more exclusions by
containment and eight witnesses. Enumeration using all the supports
leaves the same 26 eight-path groups as before, checked by
[membership digest](six604km.py), and 218 possible sevens.
An eight-path condition allows another correct vote elsewhere.

| Additional group, zero-based sorted order | Correct | Original wrong word | Strongest wrong word |
|---|---:|---:|---:|
| 0 | 8 | 147 | 251 |
| 1 | 8 | 162 | 239 |
| 2 | 8 | 119 | 340 |
| 11 | 8 | 190 | 251 |
| 12 | 8 | 227 | 227 |
| 13 | 8 | 224 | 224 |
| 19 | 8 | 230 | 230 |
| 24 | 8 | 123 | 238 |

## Losing two votes at once

Start with 366, 1500, 748, 279, 288, 845, 1448 and 280.
For each group test all 479 possible displacements. First try a
short list of necessary comparisons per correct path. A positive
proposal from this relaxed problem earns no credit. Fall back to
the full rival pool and trellis checks unless the short list gives
an exclusion. Replay every exclusion, including reused terms,
in integer wire order on this group at release 32.

| Stage | Conditions | Direct exclusions | Rechecked exclusions | Witnesses |
|---|---:|---:|---:|---:|
| Eight watched paths | 12,454 | 4,381 | 8,046 | 27 |
| 819 on 24 groups | 8,064 | 1,822 | 6,242 | 0 |
| 1052 on group 15 | 426 | 426 | 0 | 0 |

Path 748 can move in all groups except 11 and 12, at challenger
index 6. Groups 6 and 8 also admit index 5 on the same path.
That still costs just one vote. Group 15 additionally admits index
35 on 1448. All 27 conditions were checked using 19 distinct blends
with 1,536 unique winners each and a second rank calculation.
Fourteen blends gave eight correct votes and five gave nine.

The joint test on group 15 confirms the two displacements can
coincide. It gave eight correct votes, 87 for the original wrong
word and 311 for the strongest wrong word. The 819 and 1052
exclusions supply two distinct votes in that group, regardless of
which displacement occurs. Complete coverage establishes the floor.

## Disjoint weight control

All 19 displacement examples used zero weight on digit 24. Restrict
that digit to [1/4, 1] using the [paired interval](rival604kr.py).
Of the same 26 groups, 23 have integer exclusions on the entire
interval. For the three others, convert the zero coordinate in this
restricted interval back to physical weight 1/4 before rescoring.

| Group | Correct | Original wrong word | Strongest wrong word | Watched loss |
|---|---:|---:|---:|---|
| 2 | 8 | 106 | 368 | 748 |
| 15 | 8 | 153 | 276 | 748 |
| 17 | 8 | 203 | 203 | None |

The double loss fails throughout the interval. Its proof still
passes with only the 1448 challenge and correct-group conditions.
The full-domain screen had no other surviving challenger on 1448
in group 15. Thus 1448 is protected there even if 748 stays.
These disjoint regions belong to the same transmission.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction)
from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_eight604ks test_rival604kr test_ceiling604kq test_release604kp test_lower604ko test_challenge604jl test_small604jr test_guard604jq test_floor604kn test_six604km test_seven604kl test_eight604kk test_rival604kj test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B eight604ks.py
~~~

Require 120 focused tests, the membership digest, full challenger
coverage, the double loss, both replacement votes and the upper
interval checks. Stop on a tie, changed control or unresolved group.
The [604kj driver](rival604kj.py) also prints the original weight
digest checked by [604kr](rival604kr.py). The release-31 index 5
and release-32 index 6 must identify the same challenger on 748.
The witness vectors are examples and can depend on solver version.

Local checks used retained observations, solved the new conditions,
replayed the exclusions and checked all example rankings. The public
entry point regenerates the inputs. No statistical panel was repeated.

## Next check 604kt

Sindri · P0 I01 / R03. Classify all 218 possible sevens with release-32
endpoints. Require exact membership and independent scoring of every
additional witness. Project group 15's simultaneous losses onto all
eight seven-path subsets. Compare with the upper interval where 1448
is protected in the full group. Do not assume protection passes to a
subset. Keep lower tallies open until independently checked.
