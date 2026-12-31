# 604kk · A double loss still leaves eight votes for the wrong word

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**At release 31 a strict correct lead would require seven votes or
fewer.** Every feasible eight-vote region retains at least eight
votes for the original wrong leader. This is one selected wrong
EOM payload in the frozen order, with one vector of paired weights
for all paths and unique trellis winners. No delivery-rate claim.

[Plan and nine-vote check](rival604kj-results.md#next-check-604kk) ·
[driver](eight604kk.py) · [tests](test_eight604kk.py)

## Correct paths at release 31

Start with the 120 groups still possible after the [ceiling check](ceiling604ki-results.md).
Eighteen inherit a witness from a nine-vote group. Requiring all
eight named paths to choose the correct word produced 40 direct
integer exclusions, yielding 45 conflicts. Containment ruled out
54 more groups. The other eight had witnesses. An independent
enumeration retained both nines, these 26 eights and 215 possible
sevens. The latter are an upper bound.

The 26 feasible eight-path groups are unchanged from
[release 30](eight604kd-results.md). The new domain includes the
old one when digit 34 uses the raw endpoint. Equal **complete**
counts and nesting imply identical membership. This does not
imply equal winning words or vote margins at other weights.

For the eight new blends, every path had a unique winner and a
second scoring implementation checked all 1,536 winners per blend.
Group numbers are zero-based in the sorted feasible list.

| Group | Correct votes | Original wrong leader | Strongest wrong word |
|---:|---:|---:|---:|
| 0 | 8 | 147 | 251 |
| 1 | 8 | 162 | 239 |
| 2 | 8 | 125 | 333 |
| 11 | 8 | 190 | 251 |
| 12 | 8 | 227 | 227 |
| 13 | 8 | 224 | 224 |
| 19 | 8 | 230 | 230 |
| 24 | 8 | 123 | 238 |

## Displacements

For each group check paths 366, 1500, 748, 279, 288, 845, 1448
and 280 against their complete lists of possible strict defeats.
An exclusion can transfer from another group only when the same
path and challenger are tested, all required correct paths remain
and the integer proof checks on the current endpoints.

Of 5,668 checks, 2,196 gave direct exclusions, 3,445 reused
exclusions and 27 had witnesses. Path 748 could fall in every
group except 11 and 12. Groups 6 and 8 each allow two challengers
on that one path. Group 15 also permits a loss on 1448.

**The double loss is real.** One common blend displaced the
leader on 748 and 1448 in group 15. The complete ranking and
independent score check found eight correct, 87 original leader
votes and 311 for the strongest wrong word. One spare would not
suffice to prove the bound using the eight watched paths.

## Replacement coverage

| Spare | Regions tested | Conditions | Direct exclusions | Replayed exclusions | Remaining deficit |
|---|---:|---:|---:|---:|---:|
| 819 | 24 | 4,632 | 1,098 | 3,534 | 1 in group 15 |
| 1052 | 1 | 235 | 235 | 0 | 0 |

The [relaxed screen](six604kf.py) uses release-31 endpoints
throughout and credits only an integer exclusion. Each spare is
protected on the entire region, even if all potential losses
coincide. Group 15 therefore keeps six watched votes plus two
distinct spares. In groups 11 and 12 all eight watched votes are
protected. Both of those control blends actually displace 819,
which illustrates why the region matters.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction)
from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_eight604kk test_rival604kj test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B eight604kk.py
~~~

Require 47 focused tests, identical coverage, a verified concurrent
loss, and no remaining deficit. Example scores and proof reuse can
vary by solver. Local work used retained inputs, solved the new
conditions and replayed 10,508 integer exclusions. The public
driver reconstructs the preceding evidence.

## Next check 604kl

Sindri · P0 I01 / R03. Classify the 215 possible sevens. Verify
which inherit eight-path witnesses, rank every additional witness
and test the first seven watched paths with spare coverage as
needed. Require at least seven votes for the same wrong word in
every region or isolate the exact remaining conditions. Lower
tallies remain open.
