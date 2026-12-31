# 604kg · No outright correct win through release 30

December 31 · Sindri · P0 I01 / R03 · preliminary · 40126412/8.

**On this one wrong payload with the correct endpoint, even weights
chosen with knowledge of the transmitted word cannot give it a strict
plurality.** The result assumes one shared vector of paired weights
over all 1,536 paths, the frozen order through 30 strict decisions
and four ties, and a unique trellis winner on every path.
[The nesting check](nested604ka-results.md) includes release 29.
Other orders, path-dependent weights, dropping tied paths and later
releases are outside this result. No receiver or delivery-rate claim.

[Plan](six604kf-results.md#next-check-604kg) · [driver](lower604kg.py)
· [tests](test_lower604kg.py) · [replacement check](small604jr.py)

## Why the low tallies matter

The [ceiling](bound604kb-results.md) is nine correct votes. Cases with
[nine](nine604kc-results.md), [eight](eight604kd-results.md),
[seven](seven604ke-results.md) and [six](six604kf-results.md) all
retain at least as many votes for the original wrong leader. At zero
or one, at least one of the other votes must go to a wrong word.
For two through five, dispersed wrong votes might in principle leave
the correct word ahead.

Take every subset of the 26 reachable paths at each size after
discarding certified conflicts. These are upper bounds on feasible
sets. Keeping an impossible set can only make the check harder.
For size n watch the first n paths in order 366, 1500, 279, 288, 845.
A unique winner displacing the leader must beat it strictly.
Use the complete adverse-extreme challenger lists and exact paired
minimum on each path. [The relaxed test](six604kf.py) credits a
protected vote only after excluding every challenger by integer
bounds. Treat any other outcome as a possible loss.

| Correct votes | Sets | Single checks | Excluded | Open challenges | Sets affected | Joint exclusions |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 183 | 1,098 | 1,032 | 66 | 29 | 638 |
| 3 | 526 | 7,364 | 7,289 | 75 | 43 | 1,494 |
| 4 | 764 | 19,100 | 19,038 | 62 | 44 | 1,830 |
| 5 | 647 | 32,350 | 32,327 | 23 | 15 | 1,089 |
| Total | 2,120 | 59,912 | 59,686 | 226 | 131 | 5,051 |

Each of the 226 challenges has a spare. Exclude that challenge
together with **each** possible strict challenger on the spare.
Then if the watched vote falls to that word, the spare must still
vote for the leader. Spares cannot be watched or correct paths,
and different watched paths in the same set cannot share a spare.
This covers simultaneous losses. The reserve may depend on the
challenger because any one actual displacement suffices.
Every exclusion was checked in integer wire order, including reuse.
The earlier six-vote driver also explicitly rejects counting 748 twice.

## Counterexample to assuming the first reserves suffice

In two-vote sets 111, 113, 116 and 176, assigning 279 to cover
366 left gaps. Reserving 845 for 366 and 279 for 1500 closed all four.
Indices are zero-based in lexicographic order within each size.

Three-vote set 433 requires paths 547, 1049 and 1315. One verified
blend displaces the original leader on 1500 and simultaneously on
288, 1448, 1052, 819, 904, 280 and 748. On this control, independent
ranking over all paths confirmed three correct votes, eight for the
original leader and 339 for the strongest wrong word. This is an
existence check. The floor comes from the exclusions.

For challenger index 3 on path 1500 in that set, all 117 challengers
on 296 were jointly excluded. The other threatened vote on 366 uses
845. The third watched vote on 279 is protected. No unresolved
condition remains at these four tallies.

## Reproduction

Use the [604jo environment](sensitivity604jo-results.md#reproduction).
Run from this directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest test_lower604kg test_six604kf test_seven604ke test_eight604kd test_nine604kc test_bound604kb test_nested604ka
python3 -B lower604kg.py
~~~

Require 30 focused tests, the complete table and no unverified
replacement. The driver reconstructs earlier evidence and solves
the frozen assignments directly. Local validation used retained
observations and replayed the single and joint proof terms.
Solver differences can change the example weights or reuse counts.
Any coverage mismatch, tie or unproved replacement stops the proof.

## Next check 604kh

Sindri · P0 I01 / R03. Check whether digit 34 preserves the prior
endpoint on both positions for all paths. If nested, compute paired
access at release 31 and test every single-path extension of the
two nine-vote sets. Require integer exclusions or a verified witness
with an all-path tally. Separate the extension test from a global
ceiling. Keep all existing controls and production settings fixed.
