# 604ga · A 17-bit rival beats truth throughout the gain range

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](missing604fz-results.md#next-check-604ga) · [Analysis](witness604ga.py)
· [Checks](test_witness604ga.py)

**Scaling the fitted gain cannot fix 4801966.** In the native
frame, 18 distinct union words each tie or beat the correct word
at every positive scale through 1. Flat has 21 such words. The
same 17-bit error leads the training and union rivals under both
frames at both predeclared scales. It strictly beats truth across
the entire interval. It differs from the 17-bit error on 4808152.

## Why no scale works

Compare the score of truth with a rival after dividing by positive
scale s. The difference is ΔF − sΔP, where F measures fit and P
is the squared gain penalty. A rival blocks strict victory at all
scales if this difference is nonpositive at both 0 and 1. Zero
here is the limiting intercept, not a receiver setting.

| 4801966 vs leading rival | ΔF | ΔP | Difference at s = 1 | Original score margin at s = 0.5 |
|---|---:|---:|---:|---:|
| Native | −1,149.892 | −570.010 | −579.882 | −432.443 |
| Flat | −1,153.833 | −543.944 | −609.889 | −440.930 |

Use the [604fx solver](bounds604fx.py) with strict score inequalities
for every distinct union rival, independent of counts. The reference
is supplied only to evaluate the inequalities. No positive scale
meets all 561 comparisons in either frame.

| Case | Native feasible s | Flat feasible s |
|---|---|---|
| 4801966 | None | None |
| 4808152 | (0, 0.8215654072) | (0, 0.5667072413) |
| 4904735 | (0, 0.6763854975) | (0, 0.7378962640) |
| Other seven | (0, 1] | (0, 1] |

Open bounds are rounded. Four exact controls have no union rival.
For 4808152 and 4904735 the top union rival stays the same across
both frames and both fixed scales within each case. Neither is
the corresponding top training rival. All comparisons use full
word identity before measuring bit differences.

## Where the margin flips on 4801966

At full gain the center finger contributes −669.195 native and
−699.041 flat over 40 positions. Offset +2 contributes about −5
at one position and +7 adds about +95 across two positions.
The disadvantage concentrates in symbols 10–19, numbered from zero.

| Scored symbols | Native margin | Flat margin |
|---|---:|---:|
| 0–9 | +52.055 | +70.415 |
| 10–19 | −804.944 | −821.707 |
| 20–29 | +16.327 | +15.501 |
| 30–39 | +156.680 | +125.902 |
| All except 10–19 | +225.062 | +211.818 |

No other single ten-symbol omission reverses the sign. Neither
does omitting any one modulo-four fold. These sums retain the
original fitted gains, including information from the omitted
positions. They isolate a contribution to one pairwise comparison.
They do not recover the missing proposal or justify discarding
any portion of the word.

## Reproduce

Use the [604fy setup](frames604fy-results.md#reproduction) and
optional export arguments. The analysis used the same ten saved
observations. Check counts and signs exactly, margins to 0.001,
bounds to 1e−9. All 21 targeted tests passed.

~~~sh
python3 -B -m unittest test_witness604ga test_missing604fz test_frames604fy test_bounds604fx test_terms604fw test_union604fv test_front604fu
python3 -B witness604ga.py
~~~

## Next check 604gb

Sindri · P0 I01 / R03. On the ten saved observations, separate
the effect of removing symbols 10–19 from the score from removing
them as gain donors. Keep all other weights proportional, exclude
the scored fold as before, require nonempty support and use full
gain. Compare both operations separately and together against
the unchanged union, in both frames. Test the leading 4801966
rival and all 47 rivals. Require a strictly positive margin
against all and no loss of prior strict wins on other cases.
Keep the three other contiguous ten-symbol groups as controls.
Do not use this post hoc window to select or release a word.
