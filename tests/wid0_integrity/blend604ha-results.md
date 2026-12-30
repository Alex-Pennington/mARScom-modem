# 604ha · Mixing estimates from wrong words can separate the fitting list

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary feasibility

[Plan](common604gz-results.md#next-check-604ha) · [Analysis](blend604ha.py)
· [Tests](test_blend604ha.py)

**On 4801458 a mixture of three wrong words' estimates puts
truth ahead of all 35 original rivals in both views.** Its
smallest lead is 70.585. Removing truth as an estimate source
does not reduce the best margin. The optimization still knows
which word should win. Neither uniform nor vote weighting puts
the correct word first here. This is a bound on word scoring,
with no validated receiver gain.

## Fixed observations and common weights

For each [604gx list](merge604gx-results.md) use the same
nonnegative weights summing to one for both views. Each column
of M uses the [fold-excluded gain](held604ft.py) fitted from one
candidate. Each row compares truth to a rival in one view at
the same gain. The gain penalty cancels. A mixture w therefore
gives row margins Mw. All calculations keep the original mask.

Maximize the minimum row margin. For a lower bound, average the
indexed observations first, fit the channel to that average,
recompute all scores and verify the smallest difference. For
an upper bound take nonnegative row weights v summing to one.
The smallest row margin cannot exceed its weighted average,
which cannot exceed the largest column of vᵀM. The two bounds
agree within 1e−6. Repeat with the reference column removed.
The reference remains in the score comparisons.

| Input and list | Best minimum | Excluding truth as source | Uniform | Vote weighted |
|---|---:|---:|---:|---:|
| 4801458 original | 70.585 | 70.585 | −275.753 | −567.901 |
| 4801458 selected | 80.456 | 80.456 | −264.171 | −531.234 |
| 4801458 shifted | 113.105 | 113.105 | −279.090 | −435.615 |
| 4900523 original | 785.496 | 496.453 | 25.734 | 417.834 |
| 4900523 selected | 902.937 | 902.937 | 70.812 | 438.251 |
| 4900523 shifted | 800.352 | 800.352 | 97.945 | 352.294 |

Original, selected and shifted mixtures on 4801458 used 3,
4 and 3 sources respectively. Even the shifted control admits
a larger margin than the selected expansion. This does not
establish that the selected fingers generalize. On 4801793 and
4904566 the sole candidate is correct and has no rival to bound.
Rows reuse the same four signals and correlated views.

## How much of the reference input remains?

Removing the reference as a source only removes one column of M.
A different word can still select the same indexed correlation
where its two-bit label matches the reference label. Count those
matches per contributing word, then sum matching weights at each
position and average over the 40 positions before fitting. The last
column counts positions with more than 1e−8 matching weight.

| Input and list | Matches for each source | Mean matching weight | Positions |
|---|---|---:|---:|
| 4801458 original | 21, 24, 25 | 0.585278 | 32 |
| 4801458 selected | 22, 20, 24, 25 | 0.548206 | 33 |
| 4801458 shifted | 24, 24, 21 | 0.578085 | 32 |
| 4900523 original | 21, 20 | 0.505446 | 23 |
| 4900523 selected | 27 | 0.675000 | 27 |
| 4900523 shifted | 26, 27 | 0.667040 | 34 |

These are examples from one optimum per list with reference
weight constrained to zero. The counts can vary with the solution.
They measure shared observations, without estimating channel accuracy.
The same reference determines the fitted weights and the reported
margins. [Blind ranking](rank604hb-results.md) fails on 4801458.

## Reproduction

Use [604gt setup](disjoint604gt-results.md#reproduction) with
Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. The standalone
script reconstructs the inputs. This check used saved arrays.
Require unrounded bounds within 1e−6, table values within 0.001
and direct versus matrix margins within 1e−8. Alternative optimal
weights may differ. All 17 targeted tests passed.

~~~sh
python3 -B -m unittest test_blend604ha test_common604gz test_scales604gy test_merge604gx test_bounds604fx test_terms604fw
python3 -B blend604ha.py
~~~

## Next check 604hb

Sindri · P0 I01 / R03. Give each listed word its own chance
to maximize the minimum lead against every other word in both
views, without using its own gain estimate. Rank by certified
minimum lead without labels. Abstain on ties or nonpositive
best lead. Count wrong words that can also win and check the
winner before revealing truth. Require a unique correct winner
in each nonsingleton pool and preservation of every singleton.
No selection of a favorable arm after seeing outcomes.
