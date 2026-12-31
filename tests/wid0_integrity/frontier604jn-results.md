# 604jn · A fourth wrong vote blocks a shared correction

December 30 · Sindri · P0 I01 / R03 · preliminary.

A single set of weights still cannot put the correct word alone in
first place on 40126412/8 through 27 releases. The previous three
paths no longer suffice to establish this. Path 366 retains a vote
for the original wrong leader precisely where the proof needs one.

[Plan](release604jm-results.md#next-check-604jn) ·
[driver](frontier604jn.py) · [tests](test_frontier604jn.py) ·
[integer verification](challenge604jl.py).

## From eleven possible votes to three

Use the existing [order](prefix604jb-results.md) and release digit
18 after digit 27. Four tied and 27 strict digits are now free. Keep
the other nine fixed. A digit weight blends the two observations
for both bits of that digit, identically on all 1,536 training paths.
Require a unique trellis winner on every path.

1. With independent bits the favorable extrema give 11 possible
   correct votes. Pairing the bits within each path leaves seven,
   up from six. Path 125 joins 253, 407, 547, 644, 974 and 1315.
   One rival excludes 599. Integer combinations of rivals exclude
   118, 873 and 1010.
2. One common blend can win 11 of the 21 possible pairs individually.
   The other ten have strict integer exclusions. Only five triples
   have all three pairs feasible. Each of the five has a verified
   common witness. No set of four contains only feasible triples.
   Three is the maximum number of simultaneous correct votes.
3. Any unique correct plurality needs at least two votes. For a
   count of three the wrong leader must lose at least one of
   279, 280 and 1500. For two it must lose 280 or 1500. Test each
   necessary event against every feasible subset of the given size.
   The subset conditions allow additional truth wins.

| Correct votes | Subsets | Strict challengers on the required paths | Excluded | Surviving conditions |
|---|---:|---|---:|---:|
| 3 | 5 | 4 + 4 + 2 | 46 | 4 |
| 2 | 11 | 4 + 2 | 57 | 9 |

All 13 surviving conditions displace the leader on 280. I evaluated
one weight vector per condition over all paths. The original wrong
word retained 14–127 votes, with no trellis ties. These selected
examples prompted the next check. They cannot establish impossibility.

## Why one more path suffices

Path 366 was among seven original votes retained by that word
in every sampled vector. Enumeration at its worst independent
extreme found two higher-scoring words. Only one could strictly
beat it after pairing. For each surviving condition require that
challenger to beat the leader **as well** as the challenger on 280.
All 13 intersections have strictly positive integer lower bounds
on weighted sums of differences required to be negative. A scalar
encoder checked the signs and minima in transmitted order, including
both challenge directions. The same enumeration on the first three
paths includes every possible strict challenger. A tied path cannot
support an admissible assignment.

Thus with three correct votes the leader retains 279, 1500 and
366 whenever it loses 280. With two it retains 1500 and 366.
In either case it at least ties truth. The obstruction extends to
earlier nested masks, which are subsets of this one. It does not
establish behavior on a different order, a path-dependent rule,
other signals or a receiver. No new delivery or production change.

## Reproduction

Use the [604je setup](expand604je-results.md#reproduction) from this
directory. The public driver reconstructs one input. The check here
reused the existing paired observations and 604jb extrema. Solver
proposals require exact proofs or exact trellis checks. The driver
rebuilds the proof with path 366 fixed, without the exploratory
search for that path. Require the exact counts below.

~~~sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -B -m unittest test_frontier604jn test_release604jm test_challenge604jl test_joint604jj
python3 -B frontier604jn.py
# Frontier {2: (21, 11), 3: (5, 5), 4: (0, 0)} first exclusions 103 joint exclusions 13 maximum 3
~~~

## Next check 604jo

Sindri · P0 I01 / R03. Test which of the nine still-fixed digits
can individually break this obstruction. First screen the four
wrong votes and the seven accessible paths with the stored values.
Recheck any proposed witness on all paths. A negative conclusion
also needs a fresh bound on newly accessible correct paths. Prioritize
digit 36, next in the fixed order. No new signal panel.
