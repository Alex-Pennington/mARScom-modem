# 604ku · Seven correct votes still leave at least seven votes for one wrong word

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**A strict correct lead at release 32 would require six votes or
fewer.** All 130 seven-path groups retain at least seven distinct
votes for the original wrong word. [604ks](eight604ks-results.md)
and [604kr](rival604kr-results.md) cover eight and nine. This is one
stored wrong EOM payload, the frozen digit order, shared paired
weights and unique per-path winners. A tie prevents a strict lead.
No receiver change, delivery gain or population estimate.

[Plan and census](seven604kt-results.md) · [driver](floor604ku.py) ·
[tests](test_floor604ku.py) · [screen](eight604ks.py) ·
[reserve accounting](six604kf.py) · [wire replay](challenge604jl.py)

## Count lost votes conservatively

Start with 366, 1500, 748, 279, 288, 845 and 1448. For each
challenge, try necessary comparisons from earlier proof terms and
path winners, then the fixed pool if needed. Only a positive integer
exclusion in transmitted bit order protects a vote. Recheck reused
terms on the current group. Charge every other outcome as a potential
loss. Several words can cost only one vote on the same path. Allow
all threatened paths to lose together. Use each reserve at most once.

| Stage | Groups | Checks | Direct | Replayed | Unprotected | Groups short by one / two |
|---|---:|---:|---:|---:|---:|---:|
| First seven | 130 | 35,230 | 3,288 | 31,797 | 145 | 103 / 11 |
| 280 | 114 | 23,712 | 3,379 | 20,330 | 3 | 8 / 3 |
| 819 | 11 | 3,696 | 26 | 3,669 | 1 | 4 / 0 |
| 1052 | 4 | 1,704 | 676 | 1,028 | 0 | 0 / 0 |
| Total | | 64,342 | 7,369 | 56,824 | 149 | |

All eight seven-path projections of group 15 retain the possible
simultaneous loss on 748 and 1448. Group 101 can lose both 819 and
1052. It needs neither because its first seven votes are protected.
No restricted interval proof enters this count.

## Three votes can move together

Check the full product of the remaining challenges whenever three
different paths are at risk. Five of six combinations were excluded
by integer replay. Group 28 cannot lose 748, 1448 and 819 together.
Groups 57 and 83 cannot lose 748, 1448 and 280 together. Group 125
can lose those three. Challenger index 6 on 748 gave a blend with
**7 correct votes, 39 for the original wrong word and 284 for the
strongest wrong word**. Both implementations checked the 1,536
winners. The floor already allows all three losses.

## Why fewer challenges remain on the wider domain

Matching by group, path and word, all 17,550 earlier first-stage
conditions are present. Of the [158 previously unprotected](seven604kl-results.md)
conditions, 145 remain unprotected and 13 now have proofs. No
new condition remained open in that stage. All 13 proofs also
pass at the old endpoints. Each uses a correct-path rival absent
from the original fixed pool. This improves the proof coverage.
The earlier unprotected conditions were never established losses.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction)
from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_floor604ku test_seven604kt test_eight604ks test_rival604kr test_ceiling604kq test_release604kp test_lower604ko test_challenge604jl test_small604jr test_guard604jq test_floor604kn test_six604km test_seven604kl test_eight604kk test_rival604kj test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B floor604ku.py
~~~

Require 131 focused tests, all 130 groups, no remaining deficit,
all six triple checks, the observed group 125 control and the 13
old-domain replays. The driver identifies the prior challenges by
their release-31 indices and then checks the actual words. Direct
and reused counts may depend on solver version. Local validation
used retained observations, the original condition records, new
solves and independent scoring. The public driver rebuilds inputs.

## Next check 604kv

Sindri · P0 I01 / R03. Classify the 444 possible six-path groups
at release 32. Verify inherited membership, score each new witness,
and preserve the triple loss on all seven subsets of group 125.
Resolve the 334 restricted 1448 conditions across 13 subsets of
group 15 using the upper interval only. Keep that evidence separate
from the full-domain six-vote check. Lower tallies remain open.
