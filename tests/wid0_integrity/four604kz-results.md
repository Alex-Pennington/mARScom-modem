# 604kz · Four correct votes still cannot give a strict lead

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**All 772 possible four-path groups preserve at least four votes
for the original wrong payload.** Only a tally of five correct votes
could still give a strict lead at release 32. See the bounds for
[zero to two](two604kx-results.md), [three](three604ky-results.md)
and [six to nine](floor604kw-results.md).

This is one wrong payload at a valid EOM, with the frozen release
order, one shared vector of paired weights and a unique winner on
each of 1,536 paths. Each group requires at least its named paths
to be correct. The list can include impossible groups. These groups
overlap, so their count gives no estimate of delivery probability.
A tie blocks a strict lead. No receiver change or measured gain.

[Plan](three604ky-results.md#next-check-604kz) · [Driver](four604kz.py) ·
[Tests](test_four604kz.py) · [Integer checks](challenge604jl.py) ·
[Disjoint votes](six604kf.py)

## Where the fourth vote comes from

Start by testing whether every challenger to the original wrong
word can be excluded on each of four paths. Charge a path once
if even one challenger remains unresolved. Test each new path
only where more votes are needed. An unresolved challenge by
itself establishes no actual displacement.

| Paths tested | Groups tested | Individual checks | Still need one | Still need two |
|---|---:|---:|---:|---:|
| 366, 1500, 279, 288 | 772 | 63,304 | 63 | 4 |
| 845 | 67 | 5,561 | 18 | 4 |
| 748 | 22 | 220 | 18 | 4 |
| 1448 | 22 | 2,112 | 16 | 4 |
| 280 | 20 | 4,160 | 16 | 4 |
| 819 | 20 | 6,720 | 14 | 4 |
| 1052 | 18 | 7,668 | 7 | 1 |

Of 89,745 checks, 3,995 gave direct integer exclusions, 85,325
replayed earlier proofs and 425 stayed unprotected. The screen
checked all exclusions in transmitted bit order. The local audit
also replayed 13,409 distinct combinations of challenge, proof and
required paths, dropping unused correct paths when possible.

Individual votes suffice in 764 groups. In the remaining eight,
a pair supplies one more vote if **every** combination of their
remaining challenges is impossible under the same weights. The
11 joint exclusions below provide nine votes. Each pair uses
two unprotected paths, neither already credited in that group.

| Group index | Disjoint pairs | Joint exclusions |
|---|---|---:|
| 286 | 1500 and 288, 845 and 1448 | 3 |
| 288 | 288 and 748 | 2 |
| 403 | 288 and 748 | 1 |
| 442, 445 | 819 and 1052 in each | 2 |
| 447 | 288 and 819 | 1 |
| 708, 725 | 366 and 845 in each | 2 |

Indices start at zero in the sorted four-path list. The driver
also checks all eight previously ranked four-path observations
in groups 433, 447 and 713. In 713 the simultaneous loss on 819
and 296 survives. Path 296 supplied no vote in this screen.

## Why group 286 needs the right pairing

With 253, 407, 476 and 530 correct, 366 and 279 keep their votes.
The only remaining challengers on 1500 and 288 (indices 2 and 25)
cannot win together. For the fourth vote, substituting path 748
on either side of the 845 and 1448 pair fails.

| Challenges by path (index) | Correct | Original wrong | Largest tally |
|---|---:|---:|---:|
| 845 (72) and 748 (6) | 4 | 194 | 194 |
| 748 (6) and 1448 (13) | 4 | 148 | 223 |
| 845 (72) and 1448 (13) | Excluded | — | — |
| 845 (72) and 1448 (23) | Excluded | — | — |

**Which correct paths matter?** Keep the same two named challenges
in the last two rows and relax the correct-path requirements.
Every three-path subset still excludes both losses. The table
gives all minimal sufficient sets and maximal counterexamples
among the nonempty subsets of group 286.

| Index on 1448 against 845 (72) | Minimal sets excluding joint loss | Maximal sets allowing joint loss |
|---|---|---|
| 13 | {476}, {253, 407}, {407, 530} | {407}, {253, 530} |
| 23 | {476}, {407, 530} | {253, 407}, {253, 530} |

A proof holds when more correct paths are required. A ranked
counterexample also works when fewer are required. Eight triple,
12 pair and three singleton checks suffice beyond the full group.
The remaining five singleton cases follow from the pair examples.
For 476 alone the two integer proofs have four and three terms.
This suffices for these two combinations only. Relaxing the group
may introduce other challengers on either path.

## Reproduction

Use the [604jo setup](sensitivity604jo-results.md#reproduction)
on Linux x86_64 with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and
GCC 14.2. From this directory run the following commands.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_four604kz test_three604ky test_two604kx test_floor604kw test_six604kv test_floor604ku test_seven604kt test_eight604ks test_rival604kr test_ceiling604kq test_release604kp test_lower604ko test_challenge604jl test_small604jr test_guard604jq test_floor604kn test_six604km test_seven604kl test_eight604kk test_rival604kj test_ceiling604ki test_release604kh test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B -m unittest discover
python3 -B four604kz.py
~~~

Local tests passed (168 focused and 872 WID 0). Require the
stage counts, 11 verified joint exclusions, all prior
controls and 25 additional control checks (19 exclusions and six
ranked examples). Require positive margins on both named challenges
and independent verification of all 1,536 path scores per example.
Solver versions may change blends or proof reuse. Inspect any
different tally before quoting the examples. Local validation used
retained inputs and earlier results, new solves, integer replay
and independent scoring. The public driver rebuilds the inputs.
No fresh end-to-end signal generation was performed here.

## Next check 604la

Sindri · P0 I01 / R03. Use the 649 five-path groups returned by
four604kz.prepare. Start with 366, 1500, 279, 288 and 845. Recheck
integer support against each actual group before transferring
any proof. Preserve the 286 controls, especially failed pairings
with 748. Test disjoint reserves and simultaneous challenges in
groups still short. Require five votes for the same wrong word
per group or report exact deficits. A possible opening needs a
shared blend with uniquely verified winners on every path and a
strict correct lead over every wrong word.
