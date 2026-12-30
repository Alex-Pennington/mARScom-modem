# 604bn · No disjoint split gives two unique correct full-code winners on the eleven non-high words

December 30 · Sindri · P0 I04 / I01 · Preliminary [joint test](bound604bm-results.md#next-check-604bn).
**Stop searching disjoint partitions for this fixed score.** All
six original blocks and all five separate −3 dB blocks fail even
a necessary test for a unique correct decision on each side.
A second solver agrees on all sixteen blocks. This is a limitation
of one scoring rule over all unconstrained 40-bit words. It does
not exclude a different metric, a restricted list, extra framing
information or a joint decoder.

## Why testing 20 positions per side suffices

A unique optimum requires the transmitted word to have no other
word with identical visible digits. The encoder is linear in its
80 binary outputs. A subset of rank below 40 has a nonzero kernel,
so every word has an indistinguishable partner. Each symbol has
two encoded bits. Two disjoint subsets therefore need at least
20 symbols apiece, using all 40. Both must have rank 40. On each
such half every visible pattern is attainable, including all 60
single-symbol changes. If any change wins, truth cannot be that
half's optimum.

Assign each position to either side. For each of its three changes
add its energy difference to the pair differences for neighbors
on that same side. All 120 differences must be nonpositive
simultaneously. The [dynamic program](joint604bn.py) checks each
position once its eight later neighbors are known. It retains the
last 16 assignments and all reachable side counts, then checks
balance. It allows numerical slack of 1e−8 and makes no rank
restriction during search. Infeasibility thus rules out all
full-rank pairs. [Small exhaustive tests](test_joint604bn.py)
check the state reduction, balance and boundary conditions.

The [separate formulation](verify604bn.py) uses 40 binary
assignment variables, 284 same-side indicators constrained by
their two endpoints, an exact size constraint and all 120
inequalities. It recomputes coefficients from real and imaginary
components and allows 1e−6 slack. Both implementations check
feasible outputs by recomputing the observed score changes.

| Cases | No feasible assignment, both solvers | Passed necessary inequalities |
|---|---:|---:|
| 604ax original | 6 | 0 |
| 604ao separate −3 dB | 5 | 0 |
| 604ao paired +8 dB | 0 | 5 |

The first feasible masks returned on the high controls have
ranks 40/40, 40/38, 39/39, 40/40 and 39/40 in 604ao order.
Passing the inequalities alone cannot establish a unique win.
These are previously selected signals, with two blocks on one
seed. No estimate of prevalence or actual delivery gain.

After [604bj setup](split604bj-results.md), SciPy 1.17.0,
require both classifications and the dynamic program ranks above.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B tests/wid0_integrity/joint604bn.py "$D"
python3 -B tests/wid0_integrity/verify604bn.py "$D"
(cd tests/wid0_integrity && python3 -B -m unittest test_joint604bn)
~~~

## Next check 604bo

Sindri, I01. Restore the complete 40-symbol observation, including
all cross terms, and keep 604bf weights fixed. Compare truth with
every valid one- or two-input-bit neighbor on all sixteen blocks.
These rivals need not appear on either phase list. Check whether
restoring the full code removes the local obstruction and report
all high controls. A winning rival rejects unique truth optimality.
A clean local neighborhood does not establish recovery.
