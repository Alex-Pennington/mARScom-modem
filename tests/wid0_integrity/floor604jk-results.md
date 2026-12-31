# 604jk · Two individual votes are forced and a third has only two challengers

December 30 · Sindri · P0 I01 / R03 · preliminary bound.

**Pairing alone does not increase the individual floor above two.**
On 40126412/8 at the [25-release boundary](escape604ji-results.md)
the original wrong leader necessarily wins indices 280 and 1500.
For each of its other 173 original wins, a paired choice exists
that makes it lose to some word. The necessary choices may be
mutually incompatible.

[Plan](joint604jj-results.md#next-check-604jk) ·
[calculation](floor604jk.py) · [tests](test_floor604jk.py).
Start with each original path's independently adverse winner from
[604jb](prefix604jb-results.md). For 170 paths this word also
strictly beats the original at a paired vertex. Take the smaller
leader advantage for each digit separately and sum exactly.

For the remaining five paths enumerate every other word scoring
at least as well as the leader at its adverse bit extreme. This
includes any word that could tie or beat the leader at any paired
mixture. Check the exact paired minimum against every such word.
No enumeration reached the cap, and no paired minimum was zero.

| Training index | Other words at least level at adverse extreme | Strict paired challengers |
|---|---:|---:|
| 78 | 26 | 12 |
| 279 | 4 | 2 |
| 280 | 0 | 0 |
| 1242 | 19 | 9 |
| 1500 | 0 | 0 |

Under one shared blend the [truth ceiling is three](joint604jj-results.md).
A unique truth win therefore requires a triple and the original
wrong leader losing every path except the two forced ones. The
two challengers on 279 give a necessary condition with only
two alternatives. No message recovery or receiver change.

## Reproduction

Use the [604je environment](expand604je-results.md#reproduction).
This study reused the stored adverse choices. To rebuild the fixture
and check the floor run from this directory.

~~~sh
python3 -B -m unittest test_floor604jk
OPENBLAS_NUM_THREADS=1 python3 -B floor604jk.py
~~~

## Next check 604jl

Sindri · P0 I01 / R03. For all 20 possible truth triples test
both ways to displace the original leader on path 279 with one
common blend. Require an exact joint exclusion for every branch
to reject the family. Verify any survivors with exact trellis
scores on the triple and strict challenger advantage. If needed,
intersect the survivor conditions with the other small challenger
sets. A feasible necessary condition does not establish plurality.
