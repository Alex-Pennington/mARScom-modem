# 604kr · A wrong word still gets at least nine votes whenever the correct word gets nine

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**Neither maximum group gives the correct word a strict lead at release 32.**
A weight of 1/16 on digit 24 permits both groups in separate blends.
A weight of at least 1/4 rules out both, even without imposing a loss
on any wrong path. The interval between those checks remains unclassified.
Lower correct tallies could still win. This is one stored wrong EOM
payload, one frozen digit order, one shared weight per paired digit and
unique winners on all 1,536 paths. No delivery gain or rate estimate.

[Starting bound](ceiling604kq-results.md) · [driver](rival604kr.py) ·
[tests](test_rival604kr.py) · [wire replay](challenge604jl.py) ·
[paired endpoints](release604kp.py) · [scoring](rival604kj.py)

## Can one of the nine wrong votes move?

The two groups use [the original order](rival604jw.py). Recompute all
strict displacements of the original wrong word at the new endpoints.

| Path | 366 | 1500 | 748 | 279 | 288 | 845 | 1448 | 280 | 819 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Challengers per group | 3 | 13 | 10 | 34 | 32 | 83 | 96 | 208 | 336 |

Out of 1,630 conditions, 1,610 were excluded directly and 18 by
rechecking a proof from another condition. Every exclusion passed
integer replay in transmitted bit order. Only the same word on 748
survived in each group. Its zero-based position moved from 5 to 6.
The two unrestricted solutions gave the same weights as [604kj](rival604kj-results.md),
including zero on digit 24. They are paired controls on the old slice. The 604ks follow-up
compares the word identities directly and checks the digest of the
two sorted (group, weight vector) pairs printed by the 604kj driver.
A changed solver can require new example comparisons independently
of the vote bound.

For each surviving displacement test all 426 ways to displace the
same wrong word on 1052. All 852 joint conditions were excluded at
release 32. Thus eight watched votes remain and either 748 or 1052
supplies a ninth. The replacement is outside both the watched paths
and the correct set. A tie suffices to block a strict lead.

## Does this use the extra degree of freedom?

Force both positions 19 and 48 to the same nonzero weight and allow
the remaining free weights to vary. At 1/16, put the fixed weight
back into the unrestricted vector before full scoring. Check every
winner with the separate rank implementation.

| Group | Weight on 24 | Correct | Original wrong word | Strongest wrong word | Watched loss |
|---|---:|---:|---:|---:|---|
| 0 | 0 | 9 | 185 | 266 | 748 |
| 1 | 0 | 9 | 97 | 277 | 748 |
| 0 | 1/16 | 9 | 183 | 257 | 748 |
| 1 | 1/16 | 9 | 98 | 277 | 748 |

These are example blends. Other weights can move too. The count
differences do not measure an isolated effect of changing digit 24.

The full endpoint first exposed conflicts among the correct paths.
At 1/4 the solver again excluded both groups without needing the
challenger term. Verify that stronger statement by allowing **only**
correct-path terms and independently recomputing the minimum weighted
rival advantage over the entire interval [1/4, 1]. Scale all inputs
by four. Use three times raw plus full at the lower end of the pair
and four times full at the upper end. The integer lower bound remains
positive on paths 873, 974, 1010 and 1315 together for group 0, and
on path 599 alone for group 1. Hence at most eight correct votes
are possible there. The 1/4 boundary is sufficient, not a fitted cutoff.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction)
from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_rival604kr test_ceiling604kq test_release604kp test_lower604ko test_challenge604jl test_small604jr test_guard604jq test_floor604kn test_six604km test_seven604kl test_eight604kk test_rival604kj test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B rival604kr.py
~~~

Require 108 focused tests, complete condition and replacement coverage,
both upper interval proofs and both interior controls. Stop on an open
condition, tied path or different support. Solver versions can affect
example scores and reuse counts. Local validation used the stored
observations and replayed the new integer terms. The public entry point
regenerates the starting evidence. No new receiver panel.

## Next check 604ks

Sindri · P0 I01 / R03. Classify the 124 possible eights using only
release-32 evidence. Inherit the 18 subsets of the two verified nines.
Rank every additional witness. Test the first eight watched paths and
require eight votes for the same wrong word under simultaneous losses,
or record the remaining gaps. Use restricted rival lists for speed
only when every exclusion passes the full integer check. Keep all
lower correct counts open.
