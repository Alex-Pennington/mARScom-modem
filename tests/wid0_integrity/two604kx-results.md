# 604kx · Both watched votes can move, but two correct votes cannot lead

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**All 185 possible correct pairs retain at least two votes for
the original wrong word at release 32.** The two watched paths
can both lose that vote in four pairs. Distinct backups still
suffice. The [six through nine bounds](floor604kw-results.md)
and this result leave only **three, four and five** correct votes
open for a strict lead. With at most one, at least one wrong word
matches or beats it among 1,536 unique winners.

This covers one wrong EOM payload with the frozen order and shared
paired weights. A group requires at least its named correct paths.
The survivor list can include impossible groups. Evidence on these
overlapping sets gives no delivery gain or population estimate.

[Plan](floor604kw-results.md#next-check-604kx) · [driver](two604kx.py) ·
[tests](test_two604kx.py) · [vote accounting](six604kf.py) ·
[joint checks](guard604jq.py) · [integer replay](challenge604jl.py)

## Count distinct backup votes

Recompute all strict challenger lists on the full domain. An
exclusion requires positive integer replay on the current group,
including for inherited proofs. Charge every other outcome as a
potential loss. A path can supply only one vote.

| Paths | Groups | Checks | Direct | Replayed | Unprotected | Short by 1 / 2 |
|---|---:|---:|---:|---:|---:|---|
| 366 and 1500 | 185 | 2,960 | 691 | 2,127 | 142 | 43 / 9 |
| 279 | 52 | 1,768 | 410 | 1,354 | 4 | 9 / 1 |
| 288 | 10 | 320 | 107 | 205 | 8 | 4 / 1 |
| 845 | 5 | 415 | 152 | 252 | 11 | 4 / 1 |
| 748 | 5 | 50 | 15 | 14 | 21 | 4 / 1 |
| Total | | 5,513 | 1,375 | 3,952 | 186 | |

All 12 additional joint challenges were excluded. In group 38,
279 and 1500 cannot both lose across six combinations. Groups 111,
113, 116 and 178 each get one vote from 366 with 845. Group 116
gets a second from 279 with 288 after both combinations fail.
No already credited path contributes to these pairs.

## Can the first two votes actually move together?

Test all 41 combinations on the nine groups with both paths at
risk. There were 31 direct and three replayed exclusions. Seven
witnesses pass both specific challenger margins and independent
ranking of all 1,536 winners. Challenger 2 on 366 was previously
index 0. On 1500, indices 5 and 6 were 2 and 3 at release 31.
Indices start at zero. Compare by actual word.

Reset only digit 24 to raw for each nonzero witness. The original
and strongest wrong counts appear in each result column. Each
control preserves the entire correct set. Path 366 stays displaced.

| Group | Correct paths | 1500 index | Digit 24 numerator | Wrong counts | After reset | 1500 restored |
|---:|---|---:|---:|---|---|---|
| 111 | 547, 974 | 6 | 30,083,738 | 40 / 260 | 42 / 261 | Yes |
| 113 | 547, 1049 | 5 | 0 | 16 / 322 | Already raw | — |
| 113 | 547, 1049 | 6 | 4,022,699 | 7 / 291 | 7 / 291 | No |
| 116 | 547, 1315 | 5 | 0 | 22 / 331 | Already raw | — |
| 116 | 547, 1315 | 6 | 9,920,792 | 18 / 367 | 19 / 367 | Yes |
| 178 | 547, 1049, 1315 | 5 | 0 | 25 / 309 | Already raw | — |
| 178 | 547, 1049, 1315 | 6 | 9,920,792 | 18 / 358 | 19 / 359 | Yes |

The denominator is 268,435,456. Group 178 requires 1049 and 1315.
Both witnesses add 547. They belong to the three-vote region too.
These examples do not show that 1500 always returns at zero.
The unchanged group 113 example directly rules that out.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction)
from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_two604kx test_floor604kw test_six604kv test_floor604ku test_seven604kt test_eight604ks test_rival604kr test_ceiling604kq test_release604kp test_lower604ko test_challenge604jl test_small604jr test_guard604jq test_floor604kn test_six604km test_seven604kl test_eight604kk test_rival604kj test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B two604kx.py
~~~

Require 152 focused tests, all 185 pairs, the 12 backup exclusions,
41 simultaneous checks, seven scored witnesses and four paired
resets. Direct versus replayed counts can depend on solver choices.
Local validation used retained observations and proof records with
new solves and ranking. The driver rebuilds the input.

## Next check 604ky

Sindri · P0 I01 / R03. Check all 534 remaining three-path groups on
the full domain. Start with 366, 1500 and 279. Preserve both losses
on (547, 1049, 1315), with both observed challengers on 1500.
Require three distinct protected votes or record exact residual
conditions. Then check the 772 four-path and 649 five-path groups.
