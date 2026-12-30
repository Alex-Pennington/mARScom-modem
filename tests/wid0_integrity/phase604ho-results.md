# 604ho · Phase consistency separates the fitting lists only after weighting

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary feasibility

[Plan](pool604hn-results.md#next-check-604ho) · [Score and frozen weights](phase604ho.py)
· [Tests](test_phase604ho.py)

**Equal lag weights lose nine comparisons.** A single weighting
fitted to all 334 comparisons makes the smallest correct lead
0.00532515. Four signals supplied these comparisons and all four
were chosen for having the correct word in their shared lists.
There is no independent performance estimate.

## Method

At each of 40 symbols select the complex correlations indexed
by a proposed word's labels. Normalize active entries to unit
magnitude. At lag k, use only pairs with the same finger selected
at both times. Average the later phasor times the conjugate of
the earlier one over all such pairs. Take the magnitude of this
mean, separately for each lag from one through eight. A constant
phase ramp rotates the mean at a given lag without changing its
magnitude. The real-part control retains sensitivity to rotation.

Keep every shared word, including the 105 low-vote rivals omitted
from [604hl](wider604hl-results.md). The table counts rivals
beating the reference. Pairs give native / flat results. No ties
with the reference within 1e−8 for any of these three scores.

| Input | Rivals | Original gain | Mean real part | Mean magnitude | Smallest magnitude lead |
|---|---:|---|---|---|---|
| 4902794 | 45 | 0 / 0 | 0 / 0 | 0 / 0 | +0.011938 / +0.039450 |
| 4808102 | 49 | 0 / 0 | 3 / 6 | 3 / 5 | −0.018965 / −0.028479 |
| 4904698 | 2 | 0 / 0 | 0 / 0 | 0 / 0 | +0.240971 / +0.344836 |
| 4904735 | 71 | 1 / 1 | 1 / 0 | 1 / 0 | −0.007412 / +0.022003 |

## Bound and reproduction

Stack all reference-minus-rival magnitude vectors, keeping
the views separate. Maximize the smallest dot product over
nonnegative weights summing to one. [604ha bounds](blend604ha-results.md)
give 0.0053251506889522 and 0.0053251506889527. The five nonzero
weights in lag order are at 2, 3, 4, 6 and 7. The limiting
comparisons include shared wrong words with just one, two and
three votes. The largest row weight is about 0.527, on the
23-bit error at 4808102/0 flat. This fit is vulnerable to
selection effects.

Use [604hk setup](within604hk-results.md#reproduction).
This analysis used saved observations. Require exact counts
and the reported optimum within 1e−8. All 11 targeted checks
passed, including a direct phase-difference calculation.

~~~sh
python3 -B -m unittest test_phase604ho test_within604hk test_blend604ha
python3 -B phase604ho.py
~~~

## Next check 604hp

Sindri · P0 I01 / R03. Freeze frozen() before selection.
Use [604fu](front604fu.py) with salt 604hp, one new input
per stock outcome and draw order, excluding documented seeds
through this checkpoint. Compare to original gain at word
index 2 on identical shared lists in the two views. Require
the same unique leader across both views, abstaining on
ties within 1e−8 or disagreement. Require no shared wrong,
no exact losses, an exact gain and every singleton preserved.
Report absent references. Check the eight earlier 604gt and
604hd signals separately without pooling or tuning. These
are proposal diagnostics only.
