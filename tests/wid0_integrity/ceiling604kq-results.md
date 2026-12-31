# 604kq · Two old proofs fail, but nine is still the maximum

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**Exactly two groups can reach nine correct votes at release 32.
None can reach ten.** Both are the previous groups. The competing
wrong votes can change, so the [release-31 decision](lower604ko-results.md)
remains limited to its earlier domain. This is a bound for one stored
wrong EOM payload in the frozen digit order with shared paired weights
and unique per-path winners. It gives no delivery-rate estimate.

[Plan](release604kp-results.md#next-check-604kq) ·
[driver](ceiling604kq.py) · [tests](test_ceiling604kq.py)

## What survived the extra freedom

The [raw slice](release604kp-results.md) at digit 24 preserves
the two known nine-vote witnesses. The same 26 paths remain eligible.
The 33 distinct extension conflicts verified in the larger domain
also hold on its raw slice.

Recheck the original integer terms for 124 search trials and 47
additional nine-vote exclusions from [604ki](ceiling604ki-results.md).
Only 169 of the 171 retain positive margins. Discard both failed
proofs. A lost margin does not establish a feasible blend.

Recompute each reduced conflict in the new domain. This gives 286
distinct conflicts including the 33 starting ones. Compared with
the old list, 11 are absent and four newly appear. A reduced conflict
can become necessary when a smaller one no longer works. The rejected
11-path trial contains five other verified conflicts and the rejected
nine-path trial contains two. Neither needs a new solver call.

## Independent coverage check

The bit-mask search starts with all 26 paths and removes supersets
of verified conflicts. With no additional trial allowed, its upper
bound is nine. A second enumeration starts with the empty set and
grows tuples in path order. It reproduces exactly the two known nines
and no larger set. It leaves 124 possible eights, four more than the
previous upper list. Actual eight-path feasibility remains untested
at this release. Both enumerations use the same evidence.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction)
from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_ceiling604kq test_release604kp test_lower604ko test_challenge604jl test_small604jr test_guard604jq test_floor604kn test_six604km test_seven604kl test_eight604kk test_rival604kj test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B ceiling604kq.py
~~~

Require 98 focused tests, the transfer counts, positive integer checks
for every conflict used and both coverage checks. Stop if an additional
nine or a possible ten survives. A malformed proof is an error. Only
a nonpositive margin retires an otherwise valid old proof. The public
driver recreates the old terms. Local checks replayed the stored search
without a new receiver panel. Solver changes can affect the proof
terms and require a fresh audit.

## Next check 604kr

Sindri · P0 I01 / R03. Test whether one wrong word still retains
nine votes throughout each maximum group. Check the 1,630 possible
strict challenges on paths 366, 1500, 748, 279, 288, 845, 1448,
280 and 819. Use release-32 endpoints in every check and reverify
any reused proof. Require disjoint coverage of simultaneous losses or
record the exact gaps. Independently rank any new blend. Keep lower
tallies open.
