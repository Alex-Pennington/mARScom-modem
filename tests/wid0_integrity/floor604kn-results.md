# 604kn · Six correct votes force at least six for the original wrong word

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**A strict correct lead at release 31 requires five or fewer correct votes.**
All [358 six-path groups](six604km-results.md) retain at least six votes
for the same wrong word. The [earlier checks](seven604kl-results.md)
cover seven through the maximum of nine. This is one selected wrong
EOM payload under the frozen digit order, a common vector of paired
weights and a unique winner on each of 1,536 paths. A tie is possible
under this bound. No receiver change or delivery estimate.

[Plan](six604km-results.md#next-check-604kn) · [driver](floor604kn.py) ·
[tests](test_floor604kn.py) · [integer check](challenge604jl.py)

## Individual votes

Start with paths 366, 1500, 748, 279, 288 and 845. The six lists
contain 1, 5, 9, 12, 15 and 29 possible strict challengers. Relax
the correct-path conditions to necessary comparisons against a fixed
pool. An exclusion on that larger region suffices. Recheck each
integer exclusion on the current endpoints in transmitted bit order.
Count a path as threatened if any challenger remains. A spare can
supply one vote only when every challenge on that path is excluded.

| Paths | Groups tested | Checks | Still open challenges | Groups still short |
|---|---:|---:|---:|---:|
| First six | 358 | 25,418 | 429 | 312 |
| 1448 | 312 | 19,968 | 64 | 64 |
| 280 | 64 | 5,312 | 48 | 28 |
| 819 | 28 | 5,404 | 68 | 11 |
| 1052 | 11 | 2,585 | 27 | 10 |
| 904 | 10 | 2,830 | 72 | 10 |

Of 61,517 individual conditions, 4,263 had new exclusions and 56,546
reused verified proofs. The other 708 include multiple challengers
on individual paths. They do not count as 708 observed losses.

## Joint checks

Only uncredited paths can be paired. Excluding every combination
of remaining challengers on a pair guarantees one vote. No path can
appear in two credited pairs in the same group. Indices are zero-based
in sorted feasible order.

| Groups | Paths | Joint exclusions | Votes added per group |
|---|---|---:|---:|
| 112, 243, 244, 247, 250, 272, 296, 333 | 748 and 1448 | 8 × 1 | 1 |
| 318 | 1500 and 845, then 280 and 819 | 1 + 2 | 2 |
| 356 | 1500 and 819 | 1 | 1 |

All 12 exclusions passed. Group 318 had four protected votes, so
its two disjoint pairs are essential to this calculation.

## Counterexamples and independent controls

Three alternative pairings failed. Each row below is a common blend
with both losses at once. Independently checked all 1,536 winners for
each blend, including the exact set of paths voting for truth.

| Group | Both lost | Correct | Original wrong leader | Strongest wrong |
|---|---|---:|---:|---:|
| 318 | 1448 and 819 | 6 | 75 | 284 |
| 318 | 1448 and 280 | 6 | 41 | 283 |
| 356 | 1500 and 1448 | 6 | 32 | 264 |

In eight-vote group 15, 748 and 1448 can also lose together.
[All eight seven-path subsets](seven604kl-results.md#simultaneous-loss-across-groups)
and all 28 six-path subsets retain both exact challenges. None uses
that pair for credit. The seven-vote group 102 that *does* use it
requires four paths outside group 15. The new checks also compare
the seven- and eight-path lists to release 30 by identity and retain
the three simultaneous losses in [six-vote group 237](six604km-results.md).
Group 237 already obtains its sixth vote from 1448.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction)
from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_floor604kn test_six604km test_seven604kl test_eight604kk test_rival604kj test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B floor604kn.py
~~~

Require 70 focused tests, the sorted group identities, all stage
counts, complete joint coverage and all three control defeats.
Investigate any disagreement. Solver choice may affect reuse and
the specific witness scores. The public driver rebuilds prior
evidence. Local work reused stored observations and earlier proof
terms, checked all new conditions and scored the three controls.
No fresh statistical panel or independent receiver replication.

## Next check 604ko

Sindri · P0 I01 / R03. Enumerate every remaining group of size two
through five, conservatively retaining groups of unknown feasibility.
Expected counts are 184, 534, 776 and 652. Test the first n paths of
366, 1500, 279, 288, 845 for each size n. Recheck all exclusions on
release-31 endpoints. For every possible displacement require a
distinct protected replacement across simultaneously threatened
paths, or record the remaining conditions. Do not infer a strict win
from a gap in the proof.
