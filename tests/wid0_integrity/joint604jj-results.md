# 604jj · Sharing the blend across paths halves the truth ceiling to three

December 30 · Sindri · P0 I01 / R03 · preliminary access bound.

**Exactly three of 1,536 paths can return truth simultaneously**
on 40126412/8 when all use a common vector of 40 digit weights
at the [25-release crossing](escape604ji-results.md). Six were
possible with separate weights per path. The reduction concerns
the maximum possible truth count. It does not settle the lowest
possible support for a wrong rival under the same conditions.

[Plan](escape604ji-results.md#next-check-604jj) ·
[solver and checks](joint604jj.py) · [unit tests](test_joint604jj.py).

## Joint constraints

Only the six paths certified in [604jf](pair604jf-results.md) can
win even in isolation. Freeze the same 11 digits and allow a
shared continuous raw-to-compensated blend on the other 29.
Test subsets from largest to smallest. For each, minimize the
largest rival advantage across its paths, adding a better closed
word whenever the initial rivals miss one.

For an exclusion, take the nonnegative weights from the linear
program, round in units of 2⁻⁴⁰ and recompute the combined minimum
with integers. Sum the weighted endpoint differences across paths
**before** taking the smaller endpoint for each digit. A strictly
positive sum rules out simultaneous wins. Accept positive witnesses
only after rounding to a common 2⁻²⁸ grid and confirming exact
unique optima. Inconclusive numerical results stop the calculation.

| Subset size | Excluded | Verified jointly possible |
|---|---:|---:|
| 6 | 1 | 0 |
| 5 | 6 | 0 |
| 4 | 15 | 0 |
| 3 | 4 before first success | 1 |

The first successful triple is training indices 253, 547 and 644.
No need to test the remaining triples to establish the maximum.
Apply its exact weights unchanged to every path as a diagnostic.
The tested blend produced 297 distinct words. The unique leader
had 116 votes and 23 incorrect bits. Truth ranked 69th with
three votes. Just 212 paths kept their original agreement winner.
All 1,536 unique winners passed the suffix check. A different
valid blend could give a different distribution.

Two [forced votes](prefix604jb-results.md) for the original wrong
leader are insufficient to exclude three. For a unique correct
plurality every wrong word would need at most two votes, requiring
at least 767 distinct wrong words. No blind selector, delivery
gain or receiver change follows.

## Reproduction

Use the [604je setup](expand604je-results.md#reproduction). The
calculation reused stored observations. A fresh run rebuilds just
the original fixture. The exact upper bound and witness size must
hold. Solver-dependent choices can change the illustrative tally.

~~~sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -B -m unittest test_joint604jj
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -B joint604jj.py
~~~

## Next check 604jk

Sindri · P0 I01 / R03. Check whether pairing forces at least
three votes for the original wrong leader. On its original paths
bound potential defections by ranking outsiders under its adverse
bit extreme and verifying their paired endpoint advantages. Stop
when three forced votes are proved or classify all 175 paths.
Truncation cannot prove a forced vote. Three would exclude every
unique correct plurality under a common blend at this boundary.
