# 604bl · The proposal lists hide most one-symbol competitors

December 30 · Sindri · P0 I04 / I01 · Preliminary [visibility test](windows604bk-results.md#next-check-604bl).
**Reject list expansion as a general remedy for split scoring.**
Every one of the 40 windows and both parity masks has binary
rank 40. Each retains exactly 40 encoded bits from 40 input bits.
In the unconstrained tail-biting word code each visible pattern
therefore corresponds to exactly one word. A noiseless half
identifies the word but contains no redundant check.

The [rank calculation](visible604bl.py) encodes each basis vector
two ways and compares finite-list distances by direct re-encoding
and by binary matrix multiplication. Both teachers give the same
minimum distances on the high controls. A single distinguishing
symbol occurs at 63/200 high window positions per teacher.
The 604bk failed window at offset 39 on 29126415/0 has 21 such
rivals per teacher. One wins. None of the ten high parity subsets
has a listed one-symbol rival.

| +8 dB seed / block | Windows with listed distance 1 | Minimum even / odd | Windows with superior one-symbol rival over full code | Superior even / odd counts |
|---|---:|---|---:|---|
| 29126412 / 3 | 13 | 3 / 3 | 1 | 0 / 0 |
| 29126415 / 0 | 12 | 3 / 3 | 23 | 0 / 2 |
| 29126415 / 4 | 10 | 2 / 3 | 26 | 0 / 2 |
| 29126416 / 2 | 15 | 2 / 3 | 1 | 0 / 0 |
| 29126417 / 0 | 13 | 3 / 3 | 20 | 1 / 0 |

The [complete one-symbol comparison](neighbors604bl.py) changes
each retained digit to each of its three alternatives. Only its
energy and the incident phase products change. Independently
rescore the largest improvement. All 60 nontrivial differences
per view are separated from zero by more than 1e−9. Truth loses
to at least one such alternative in 71/200 high windows and
3/10 high parity subsets, compared with 1/200 and 0/10 when
restricted to the union of both phase lists. All 440 windows and
22 parity subsets on the other eleven words have a superior
alternative over the full code. No inference that other windows
are global winners. The 40 masks, teachers and paired words reuse
data. These are diagnostic codewords, with no framing constraints,
receiver substitution, delivery counts or population risk estimate.

Use [604bj setup](split604bj-results.md) with external scratch D.
Require exact tables and all score checks.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/wid0_integrity/visible604bl.py "$D"
python3 -B tests/wid0_integrity/neighbors604bl.py "$D"
(cd tests/wid0_integrity && python3 -B -m unittest test_visible604bl)
~~~

## Next check 604bm

Sindri, I04. For each possible single-symbol change, find its
smallest possible score advantage over all 20-position subsets
containing that symbol. Count strictly positive lower bounds and
check the minimizing masks directly. One such change excludes
joint truth optimality for every complementary pair of full-rank
halves on that block. Report low and high controls separately.
Do not apply the implication to rank-deficient halves.
