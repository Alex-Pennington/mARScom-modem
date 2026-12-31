# 604jz · No outright correct win through release 29

December 30 · Sindri · preliminary · P0 I01 / R03.

**On 40126412/8 no common paired blend through release 29
can give the correct word more votes than every rival.**
This remains true even if the transmitted word is known when
choosing weights. Every one of 1,536 paths must have a unique
trellis winner. The search frees 29 strict decisions and four
ties in the frozen order, so earlier nested masks are included.
This is one selected wrong payload. Other orders, path-specific
weights, ties and later releases remain outside the result.

[Plan](seven604jy-results.md#next-check-604jz) · [driver](lower604jz.py)
· [tests](test_lower604jz.py) · [matching rule](small604jr.py)

## Proof by correct tally

[604ju](maximum604ju-results.md) bounds the correct tally at nine.
[604jw](rival604jw-results.md), [604jx](eight604jx-results.md) and
[604jy](seven604jy-results.md) separately force at least as many
votes for the original wrong leader at nine, eight and seven.
For zero or one correct vote, another word necessarily has at
least one vote. The one-path screen supplies reusable exclusions.

For each remaining size start with every subset of the 19 reachable
paths that contains no certified conflict. This **upper bound on
possible sets** includes any feasible set. No solver claim about
feasibility is needed. Test the first n watched paths in order
366, 288, 279, 819, 845, 1500. Each condition asks whether a
particular challenger can strictly beat the leader on that path
while all named paths vote correctly. Reuse only the same
challenge, and check the scalar integer bound on every reuse.

| Correct tally | Sets checked | Conditions | Excluded | Possible losses | Joint checks |
|---:|---:|---:|---:|---:|---:|
| 1 | 19 | 19 | 14 | 5 | 0 |
| 2 | 110 | 440 | 425 | 15 | 65 |
| 3 | 310 | 2480 | 2471 | 9 | 39 |
| 4 | 498 | 5976 | 5932 | 44 | 183 |
| 5 | 488 | 7808 | 7782 | 26 | 145 |
| 6 | 299 | 6279 | 6273 | 6 | 41 |

Across tallies two through six, 100 of 22,983 challenges needed
a substitute. For each, choose another original vote outside the
watched and correct sets. Exclude every strict defeat on that
substitute jointly with the threatened vote's defeat. All 473
required exclusions passed. Different watched paths in one set
must use distinct substitutes, even if no simultaneous loss has
been demonstrated. For example, at six, lexicographic set 257
(zero-based) uses 1052 for 819, 904 for 845 and 280 for 1500.
The same rival therefore has at least n votes whenever truth
has n. No assumption of independence between paths is needed.

## Reproduction

Use the [604jo setup](sensitivity604jo-results.md#reproduction).
In this directory run

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_lower604jz test_small604jr test_seven604jy test_guard604jq
python3 -B lower604jz.py
~~~

Require 12 focused tests, all six rows and 473 joint exclusions.
The driver regenerates the observation and prior proofs. Local
work reused those inputs, checked the new screens and replayed
the selected joint proofs with the public matching rules.
This closes only the release-29 question. No receiver change,
new case or measured delivery improvement.

## Next check 604ka

Sindri · P0 I01 / R03. Free digit 39 in addition to 36 and 23
in the next nested mask. Bound individual access and try one-path
extensions of both nine-vote maxima. For each new strict witness,
check every path and rank the correct and strongest wrong payloads.
Only a unique correct plurality reopens this route as a possible
recovery. Failed extensions alone cannot rule out other sets.
