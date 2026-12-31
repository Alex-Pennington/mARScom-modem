# 604ke · Seven correct votes still cannot win outright at release 30

December 30 · Sindri · preliminary · P0 I01 / R03 · 40126412/8.

**The original wrong word retains at least seven votes in every
feasible seven-path region.** Together with [604kd](eight604kd-results.md)
and [604kc](nine604kc-results.md), this leaves six or fewer correct
votes for any outright win at this release. A tie is not an
outright win. This is one selected WID 0 wrong word under one
common blend with paired digits and unique path winners.
No assertion about other releases, other signals or a delivery gain.

[Plan](eight604kd-results.md#next-check-604ke) ·
[driver](seven604ke.py) · [tests](test_seven604ke.py)

## Which sets survive

A region requires seven named paths to choose the correct word,
allowing others to do so too. Of 229 possible sets, 124 inherit
witnesses from the 26 feasible eights. Among 105 new sets,
51 direct exclusions supplied 52 checked conflicts, ruling out
48 more sets by containment. Six new feasible witnesses remained.
Independent enumeration after removing conflicts gives 130 sevens,
26 eights, two nines and no larger set. Of 460 still possible
sixes, 348 inherit witnesses.

At the six new witnesses all 1,536 path winners were tallied
and their scores checked independently. In tuple order the original
wrong word received 107, 131, 282, 157, 175 and 173 votes. The
strongest wrong tallies were 332, 306, 282, 302, 175 and 227.
The correct tally was seven each time. These examples alone
cannot exclude a different outcome at another point.

## Bound across each region

Start with seven paths voting for the same wrong word before
blending. Order by increasing challenger count. Check every
alternative able to beat that word under paired endpoint bounds.
A scalar integer exclusion can be reused only after replay with
the same path, challenger and a sufficient subset of the correct
conditions. A surviving challenger leaves that vote unprotected
even if it could not coexist with other threats.

| Paths | Regions tested | Alternatives per region | Checks | Regions still short |
|---|---:|---:|---:|---:|
| 366, 1500, 748, 279, 288, 1448, 845 | 130 | 77 | 10010 | 113 |
| 280 | 113 | 42 | 4746 | 10 |
| 1052 | 10 | 47 | 470 | 3 |
| 819 | 3 | 53 | 159 | 0 |

The first pass gave 1,289 fresh exclusions, 8,579 replayed
exclusions and 142 surviving alternatives, 132 on 748 and ten
on 1448. Count at most one lost vote per distinct path. This
leaves 103 regions needing one substitute and ten needing two.
After testing 280, seven need one and three need two. Path 1052
is protected across all ten. Path 819 is protected across the
last three. All substitutes are distinct, outside the correct
sets and tested without assuming other votes actually fall.
This establishes a lower bound on a single rival's vote count.

## December 30 review of ties

The [tally](plurality604iq.py) requires unique path winners. The
[challenge list](release604jm.py) searches for a strict victory.
To check the boundary independently, include equality by asking
the [integer trellis](escape604ji.py) for scores above the original
word's pessimistic score minus one. Require complete enumeration.
For each other word, minimize the original word's lead using the
[paired digits](cube604it.py). The ten watched and spare paths
give the same 219 strict path and challenger pairs by count and
zero alternatives whose best possible margin is exactly a tie.

A strict challenger can still tie at an intermediate blend. This
check does not extend the census to tied paths or establish a
unique aggregate winner. The driver now also requires exactly
348 distinct six-path subsets of the 130 feasible sevens.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction).
From this directory run

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B seven604ke.py
~~~

Expect 17 tests, six scored witnesses, the census above and zero
unprotected regions after 15,385 checks. Representative scores
and reuse depend on solver choices. The local check used retained
paired observations and the preceding exclusions. New work covered
the new sets, fresh rankings, integer proofs, spare paths and a
replay of the complete coverage checks. No repeated signal panel.

## Next check 604kf

Sindri · P0 I01 / R03. Classify the remaining 112 six-path sets,
rank any new witnesses and check a six-vote floor with 366, 1500,
279, 288, 1448 and 845 first. Avoid 748 as a primary requirement
given its 132 surviving challenges here. Reuse only checked proofs.
Require at least six votes for the same rival across each region
or identify precisely which conditions remain open. Preserve all
paired protections. Do not extrapolate to smaller tallies.
