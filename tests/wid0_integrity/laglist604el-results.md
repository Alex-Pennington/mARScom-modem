# 604el · One new rival breaks the fitted lag score

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject the frozen lag score for direct substitution.** On
4803416/6 it withstands the phase rivals but generates a new
21-error word that beats the reference by 49.211345. The correct
word is still missing. On block 2 the exact leader survives.
These are shadow comparisons on the discovery case.

[Plan](lagtransfer604ek-results.md#next-check-604el) ·
[analysis](laglist604el.py) · [tests](test_laglist604el.py)

| Block | Pool | Distinct | Nearest errors | Leader errors | Reference margin | Rivals ahead |
|---|---|---:|---:|---:|---:|---:|
| 2 | 604eh plus phase | 13,745 | 0 | 0 | 48.787354 | 0 |
| 2 | Plus split lag | 15,995 | 0 | 0 | 48.787354 | 0 |
| 6 | 604eh plus phase | 13,274 | 5 | 17 | 200.787064 | 0 |
| 6 | Plus split lag | 15,977 | 5 | 21 | −49.211345 | 1 |

Rebuild the four [phase lists](mix604eg-results.md) and append
them to [604eh](training604eh-results.md). Generate two additional
joint lists at width 24 using the [frozen weights](lagbound604ej-results.md#next-check-604ek)
on the first and stock-refined labels. The correct block 2 word
ranks 177 on the first list. Neither block 6 list comes closer
than nine bits. The new block 6 winner enters at rank 432 on the
refined list only. Margin uses the separately calculated reference
score minus the best wrong score. Re-encoding verifies consistency
between the training and ranking calculations.

On block 6, replacing the training labels with known correct digits
puts the reference first in the resulting joint list. This makes
it a fixed point of that training and search operation. It does
not show that an actual receiver can reach it or that wrong fixed
points are absent. No oracle list enters the pool. The six previous
controls tested the score on narrower lists only.

## Reproduce

Prepare B as in [604ek](lagtransfer604ek-results.md#reproduce).
Require exact counts and ranks, margins within 1e−6. All 300 WID 0 tests passed.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/laglist604el.py" "$B"
(cd "$P" && python3 -B -m unittest discover -p 'test_*.py')
~~~

## Next check 604em

Sindri, I01 / I04 / R03. On each 604el pool take the leading
two words by frozen score. Refit once per word using its own labels,
then regenerate the joint list. Count incorrect fixed points and
exact proposals. Require the block 2 reference to reproduce itself,
no wrong fixed point and actual block 6 coverage before considering
this as a discriminator. If a wrong word repeats, test whether
one of the two tap contributions alone also favors that wrong
word over truth with the same labels. Keep 32126442 untouched.
