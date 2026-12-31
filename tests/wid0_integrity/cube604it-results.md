# 604it · Even oracle mixing leaves six of ten wrong paths blocked

December 30 · Sindri · P0 I01 / R03 · preliminary access bound.

**Reject independent weighting per Walsh digit as a complete
repair for these paths.** On six of ten selected wrong paths, one
fixed rival per path strictly outscores truth for every allowed
mixture. Four paths have a verified mixture making truth the
unique winner. Giving the two soft bits independent weights adds
one winner at 40126433/5. No receiver has access to these oracle
choices. No delivered message changed.

## Matched evidence

[Plan](gap604is-results.md#next-check-604it) · [calculation](cube604it.py)
· [checks](test_cube604it.py). Keep the first two correct and first
two leading wrong paths of [604ir](erase604ir-results.md). Entries
are counts of unique correct winners among the two originally
wrong paths. The last column checks both original correct paths
at the fixed 24-digit switch.

| Seed / word | Per digit | Per bit | Positive controls |
|---|---:|---:|---:|
| 40126412 / 8 | 0 | 0 | 2 |
| 40126433 / 2 | 2 | 2 | 2 |
| 40126433 / 5 | 0 | 1 | 2 |
| 4803671 / 6 | 0 | 0 | 2 |
| 4909157 / 3 | 2 | 2 | 2 |

Treat each path separately. An exclusion does not exclude the
word on other paths. In particular 4803671/6 is an exact stock
recovery despite two blocked wrong alternatives. At 4909157/3
both wrong paths can reach truth using the raw view alone.

## How to check the bound

For one rival, group its signed score difference from truth by
transmitted digit. At each digit take the smaller difference
between the two views. Sum these minima. A strictly positive
total excludes truth throughout the 40-dimensional unit cube
since each digit contributes linearly in its own weight.

Use the [604in pool](blend604in-results.md) for screening.
Where necessary a linear program searches for weights that
minimize the largest rival advantage. Check positive witnesses
on the complete closed trellis with integer scores after rounding
weights to multiples of 2⁻²⁸. Reject unverified outcomes.
Every negative in this test had a single strict rival. The
combination check in the code was unnecessary for these six.

For the follow-up allow a different mixture per soft bit. For
each bit choose the endpoint giving the larger signed contribution
to truth. This simultaneously maximizes the gap over every rival.
A matching bit cancels in the difference and a differing bit
doubles the signed contribution. Check the resulting best word
over all starts. All maxima here were unique.

Use the [604im setup](depth604im-results.md#reproduction) with
SciPy (tested 1.17.0) from tests/wid0_integrity. A fresh checkout
regenerates four selected signals. Analysis used cached scores
only. These are dependent paths on inspected signals.

~~~sh
python3 -B -m unittest test_cube604it test_gap604is
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B cube604it.py
~~~

## Next check 604iu

Sindri · P0 I01 / R03. Bound the possible plurality over all
1,536 training paths per word. With independent soft-bit weights
per path, count the paths on which truth can win at its most
favorable endpoints. Count paths guaranteed to return the same
leading wrong word even at its least favorable endpoints. If
the wrong floor reaches the truth ceiling, reject any strict
plurality rescue for that word. Otherwise keep the comparison
open. Use the original two damaged messages and two exact controls
without new signals. Check ties and the 604it subset exactly.
