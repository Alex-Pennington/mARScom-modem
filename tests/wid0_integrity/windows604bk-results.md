# 604bk · One shared rival explains both missing high-control confirmations

December 30 · Sindri · P0 I04 / I01 · Preliminary [rotating split](split604bj-results.md#next-check-604bk).
**Reject arbitrary disjoint windows as a lossless confirmation
test.** For 29126415 block 0 at +8 dB, two orientations abstain
because a single wrong rival wins one side. Both teachers see
that rival when assigned positions 39 and 0–18. The rival has
22 wrong payload bits and differs at 16 encoded symbols. Only
symbol 39 distinguishes it inside that subset.

| Group | Exact confirmations | Wrong confirmations | Abstentions |
|---|---:|---:|---:|
| Six original blocks × 40 | 0 | 0 | 240 |
| Five separate −3 dB blocks × 40 | 0 | 0 | 200 |
| Five matched +8 dB blocks × 40 | 198 | 0 | 2 |

No leader ties. The [observer](windows604bk.py) rotates the start
of A's 20-symbol window and assigns the complement to B. The mask
wraps, the signal does not. A starts at 39 or 19 on the two misses.
These swapped assignments are one event. Offsets reuse observations.
None of the eleven non-high pairs has truth on both lists.

The [paired check](lost604bk.py) finds exactly one rival ahead
of truth on that subset. The rival wins by 1.307635 there, loses
by 325.654520 on the complement and loses by 490.186435 on all
symbols including cross-boundary pairs. At 39 no other retained
symbol is within eight positions, so only energy can distinguish
these words there. This is a loss of offline confirmation, with
no decoder change or evidence of an incorrect new delivery.

After [604bj setup](split604bj-results.md) with the external scratch
directory D, require exact counts, positions and score differences
within 0.00001.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/wid0_integrity/windows604bk.py "$D"
python3 -B tests/wid0_integrity/lost604bk.py "$D"
(cd tests/wid0_integrity && python3 -B -m unittest test_windows604bk)
~~~

## Next check 604bl

Sindri, I04. For each high control and each teacher count the
minimum number of visible encoded differences from truth among
all rivals. Check whether a singleton visible difference is unique
to the failed subset and whether parity masks avoid the same
exposure. Compare the complete 40-bit code's observable dimensions
with the finite lists. No refit, replacement or receiver change.
