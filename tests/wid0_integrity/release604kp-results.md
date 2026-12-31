# 604kp · The added path fails when the two weights must agree

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**Release 32 still has 26 individually reachable correct paths.**
Neither known nine-vote set can extend to ten. A different group
could reach ten. The [release-31 result](lower604ko-results.md)
does not establish a limit in this larger domain. One wrong EOM
payload and no measured receiver gain.

[Plan](lower604ko-results.md#next-check-604kp) ·
[driver](release604kp.py) · [tests](test_release604kp.py)

## Cumulative change

Free digit 24 after 36, 23, 39 and 34. The earlier
[one-digit check](sensitivity604jo-results.md) freed digit 24 alone
from release 27. At both transmitted positions 19 and 48, the
previous fixed values agree with raw on all 1,536 paths. Setting
the new common weight to raw therefore preserves every prior blend.

With the two positions allowed to vary independently, 58 of the
254 all-free possibilities survive the favorable extreme, up from
57. The addition is path 1291. When the two positions share a weight,
a single rival excludes this path. The paired check leaves the same
26 correct paths. The remaining 32 exclusions comprise 25 single
rivals and seven mixtures. All 32 passed scalar integer verification.

Adding each of the other 17 paths to each known nine-vote group
gave 34 integer exclusions with 33 distinct supports. Support counts
at sizes two through six were 7, 11, 9, 6 and 1 respectively.
The exclusions were computed on the new domain. No extension blend
qualified for ranking.

## The competing votes changed

On every watched path, all previous challengers remain and at least
one new word can strictly beat the original wrong leader. Counts
are possible path and word combinations. They can require different
weights and do not give a count of simultaneous losses.

| Release | 366 | 1500 | 279 | 288 | 845 | 1448 | 280 | 1052 | 819 | 904 | 748 | 296 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 31 | 1 | 5 | 12 | 15 | 29 | 64 | 83 | 235 | 193 | 283 | 9 | 512 | 1,441 |
| 32 | 3 | 13 | 34 | 32 | 83 | 96 | 208 | 426 | 336 | 580 | 10 | 856 | 2,677 |

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction)
from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_release604kp test_lower604ko test_challenge604jl test_small604jr test_guard604jq test_floor604kn test_six604km test_seven604kl test_eight604kk test_rival604kj test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B release604kp.py
~~~

Require 94 focused tests, both raw positions, the 26 identities,
all 66 scalar checks and strict inclusion of the old challenger
lists. The public driver regenerates the observations. Local checks
used prior observations and the stored release-31 and all-free bounds.
The new extreme, paired decisions, extensions and challenger lists
were evaluated for release 32. No additional receiver panel.

## Next check 604kq

Sindri · P0 I01 / R03. Test the global maximum over these 26 paths.
Try the prior search and nine-vote exclusions on release-32 endpoints.
Reuse only positive integer proofs. Reopen any lost support, solve
remaining sets and enumerate survivors independently. Rank every new
witness over all paths. Keep the rival-vote guarantee separate.
