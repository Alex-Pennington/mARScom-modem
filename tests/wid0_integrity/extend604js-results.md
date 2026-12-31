# 604js · The next release reaches nine correct votes, still far behind

December 30 · Sindri · preliminary · P0 I01 / R03 · 40126412/8.

[Plan](small604jr-results.md#next-check-604js) · [driver](extend604js.py)
· [tests](test_extend604js.py) · [prior access](sensitivity604jo-results.md).

**Digit 23 after 36 breaks the six-vote ceiling.** A common paired
blend with the first 29 strict decisions and four ties free can give
nine paths unique correct winners. All tested blends lost. Nine is
a lower bound on the maximum here. No previously rejected mask was
reopened. This is an oracle diagnostic on one selected observation.

| Check | Through 36 | Through 36 then 23 |
|---|---:|---:|
| Paths reachable with independent bit weights | 18 | 36 |
| Paths reachable individually with paired weights | 9 | 19 |
| Correct votes under one shared vector | At most 6, attained | At least 9, at most 19 |

Reapply the favorable extreme to all 254 potentially reachable paths.
On the 36 survivors require a paired witness or an integer exclusion.
The 19 reachable paths are 87, 118, 125, 253, 407, 416, 433, 547,
599, 644, 834, 871, 873, 952, 974, 1010, 1049, 1077 and 1315.

For each of the seven earlier six-path sets, try each of the 13
remaining paths. The 91 proposals reduce to 83 distinct sets.
[Joint optimization](joint604jj.py) excludes 65 with integer proofs
and returns verified witnesses for 18. Each earlier set extends in
at least three ways. Paths outside a proposed set may also vote
correctly. A shared vector can certify several proposals.

| Tally over all 1,536 paths | Observed |
|---|---|
| Distinct shared vectors among 18 witnesses | 12 |
| Correct votes by proposal | 7 on six, 8 on ten, 9 on two |
| Original wrong leader | 95 to 237 votes |
| Strongest wrong word | 224 to 314 votes |
| Smallest paired deficit to the winning word | 216 votes |

For instance the set 125, 253, 407, 547, 644, 873, 1010 produced
nine correct votes against 190 for the original leader and 264 for
the strongest word. Every path was checked for a unique winner
and independently ranked. The 18 results share inputs and weights.
They give neither an incidence estimate nor a bound on the best
possible margin. Optimizing named wins need not minimize rival votes.

## Reproduction

Use the [604jo setup](sensitivity604jo-results.md#reproduction).
The local check reused the earlier observation, all-free bound and
six-path sets. The driver rebuilds them, checking each distinct vector
once against the union of its required paths. From this directory run

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_extend604js test_small604jr test_sensitivity604jo
python3 -B extend604js.py
~~~

Expect 11 tests and the table above in the pinned environment.
Require exact access, 18 feasible extensions out of 83 and full
unique rankings. Solver choice can change representative vectors.

## Next check 604jt

Sindri · P0 I01 / R03. Tighten 9–19 by testing all 19 paths jointly.
If infeasible, branch only on paths used in a verified conflicting
subset. Cache conflicts, prune sets no larger than a verified witness
and cap the first pass at 128 new solves. Require an integer proof
for every prune by conflict, a full tally for any improved witness
and explicit bounds for unresolved branches. No margin claim from
a maximum alone. Reuse the observation.
