# 604kj · A nine-vote correct tally cannot take a strict lead

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**At release 31, both maximum groups force at least nine votes for
the original wrong word.** A strict correct lead would need at most
eight votes. This concerns one selected wrong EOM payload, the frozen
order, one shared blend across 1,536 paths and unique per-path winners.
A tie between payload tallies would also prevent a strict lead.
No change to the receiver, no estimate of a delivery rate.

[Plan and ceiling](ceiling604ki-results.md#next-check-604kj) ·
[driver](rival604kj.py) · [tests](test_rival604kj.py) ·
[replacement rule](small604jr.py)

## Check against the original leader

The [ceiling test](ceiling604ki-results.md) leaves two possible sets
of nine correct paths. In each, watch the same nine original votes
for the wrong leader. Any strict displacement must be by a word in
the [release-31 list](release604kh-results.md).

| Path | 366 | 1500 | 748 | 279 | 288 | 845 | 1448 | 280 | 819 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Strict challengers | 1 | 5 | 9 | 12 | 15 | 29 | 64 | 83 | 193 |

Of 822 conditions, 811 gave direct exclusions and nine reused
exclusions after replay in integer wire order. The sole remaining
challenge in each group is index 5 on path 748. The index is
zero-based in the enumerator's order. Both witnesses were ranked
on every path and checked with a second scoring implementation.

| Group in the [original order](rival604jw.py) | Correct | Original wrong leader | Strongest wrong word | Watched path lost |
|---:|---:|---:|---:|---:|
| 0 | 9 | 185 | 266 | 748 |
| 1 | 9 | 97 | 277 | 748 |

The example counts do not bound nearby blends. For each remaining
challenge require that 1052 retain its vote whenever 748 loses.
All 235 ways to displace 1052 were excluded jointly with that
challenge in each group. Every one of the 470 exclusions was checked
in integer wire order. Path 1052 is outside both the nine watched
paths and the correct set. Thus in either case at least eight
watched votes remain and a ninth is guaranteed on 748 or 1052.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction)
from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_rival604kj test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B rival604kj.py
~~~

Require 40 focused tests, the two specified threats and no open
joint check. Example weights and reuse counts can depend on solver
version. Both controls must have exactly nine correct votes, lose
748 alone among the ten checked paths and keep at least nine
original votes. The driver regenerates the preceding evidence.
Local validation used retained observations, solved the new
conditions and independently replayed the exclusions.

## Next check 604kk

Sindri · P0 I01 / R03. Classify all 120 possible eight-path groups
with the new endpoints. Inherit only verified subsets of the two
nines. Rank new witnesses on every path. Check the first eight
watched paths and require eight votes for the same wrong word,
using distinct replacements under simultaneous losses. Record any
unresolved group explicitly. Keep lower tallies separate.
