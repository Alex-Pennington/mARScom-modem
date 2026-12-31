# 604jx · Eight correct votes cannot win outright either

December 30 · Sindri · preliminary · P0 I01 / R03 · 40126412/8.

**A unique correct plurality at release 29 would require at most
seven correct votes.** The same original wrong word must retain
at least eight votes whenever eight specified paths vote correctly.
[604jw](rival604jw-results.md) separately covers both nine-vote
maxima. The result assumes all 1,536 trellis winners are unique,
one shared vector of paired weights and the frozen release order.

[Plan](rival604jw-results.md#next-check-604jx) · [driver](eight604jx.py)
· [tests](test_eight604jx.py) · [challenge checks](guard604jq.py).

## All feasible eight-path requirements

Of the 36 possible sets, 18 are subsets of the two maxima.
Reading the [604js](extend604js-results.md) vectors on the reachable
paths supplied one more. Four distinct vectors had eight votes,
three on sets already covered. The added set was 125, 253, 407,
547, 644, 871, 974, 1315. Prior witnesses are passed through the
driver so the same proposals need no repeat optimization.

Of the remaining 17 sets, nine direct integer exclusions also
eliminated three further supersets of the conflicting terms.
All five new witnesses had eight correct votes and unique winners
independently ranked on every path.

| Required paths | Original wrong votes | Strongest wrong votes |
|---|---:|---:|
| 118, 253, 407, 547, 644, 873, 974, 1315 | 146 | 233 |
| 118, 253, 407, 547, 644, 974, 1049, 1315 | 162 | 239 |
| 118, 253, 433, 547, 644, 974, 1049, 1315 | 125 | 333 |
| 125, 253, 407, 644, 871, 974, 1010, 1315 | 230 | 230 |
| 253, 407, 547, 644, 873, 974, 1049, 1315 | 121 | 200 |

A mask census confirms 24 feasible eight-path requirements, two
nine-path maxima and at most 129 possibilities for seven. A named
eight-path requirement permits additional correct votes. In particular
an inherited subset need not be attainable as an exact tally of eight.

## Coverage throughout each region

Use the first eight watched paths from 604jw. They have 31 strict
challengers in total. Of 24 × 31 conditions, 280 had fresh integer
exclusions and 463 reused exclusions for the same challenge. Every
use rechecked the scalar wire-order sum over the new region.

One condition survived. If 125, 253, 407, 547, 644, 873, 974 and
1315 vote correctly, challenger 3 on path 1448 can strictly beat
the original leader. All eight strict defeats of that leader on 904
were excluded jointly with this loss. Thus 904 replaces 1448.
Seven other watched paths keep voting for that same wrong word.

## Reproduction

Use the [604jo setup](sensitivity604jo-results.md#reproduction).
The public driver rebuilds the observation and earlier proofs. The
local diagnostic reused them and checked every new certificate.
In this directory run

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_eight604jx test_rival604jw test_guard604jq test_small604jr
python3 -B eight604jx.py
~~~

Require 13 tests, 24 sets, 744 first checks, eight joint exclusions
and no unresolved branch. Solver choices may change representative
vectors. No new receiver measurement, general success rate or
deployment candidate.

## Next check 604jy

Sindri · P0 I01 / R03. Classify the 129 seven-path possibilities.
Start with subsets of the 24 eights and the 18 earlier seven-path
witnesses. Reuse exclusions only after checking their support.
Test the first seven watched votes and distinct replacements on
remaining conditions. Require a seven-vote floor for the same
rival on each feasible set or name the open cases. Treat six and
below separately. Keep all checks on the existing observation.
