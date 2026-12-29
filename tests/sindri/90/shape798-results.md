# 798 · A shared monotone curve cannot remove a 150S local competitor

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/3d0fee85de628e5ba842ad360eda85ada70f1aba/SINDRI_STATUS.md)

**Reject a shared odd nondecreasing map on the four repeats before
uncapped summation.** Even choosing that map for seed 6760102 alone
cannot put truth strictly ahead of every rival in block 7. This extends
the [linear check](weights686-results.md) in a different direction.
Separate curves per repeat, changes to the underlying observations
and nonlinear operations after addition remain outside this result.

## Integer check

Keep the [685 observations](repeats685-results.md) and fix both boundary
states to truth. For each alternative information sequence in
[shape798.py](shape798.py), re-encode its difference from truth over
bits 630–719. At every changed coded position take all four soft
values x oriented toward the correct bit. Oddness permits this sign
change before mapping. For each threshold k from 1 through 128, count
x ≥ k minus x ≤ −k across those values. Call that count T(k).
The cost relative to truth is the sum over k of T(k) times
f(k) − f(k−1), with f(0) = 0. Every increment is nonnegative.

| Rival multiplier | Cost with identity | Highest magnitude touched |
|---:|---:|---:|
| 16 | −180 | 81 |
| 6 | −836 | 106 |
| 19 | −12 | 106 |

The weighted sum of the three counts ranges from −333 to −7 at
thresholds 1–106 and equals zero thereafter. If f(106) > 0 at least
one rival wins strictly. Otherwise all three tie. The proof needs no
floating point optimizer. The search that suggested the paths alternated
maximizing a common margin on known rivals with adding the cheapest
closed rival at the proposed weights.

## Controls and limits

Count strictly positive minimum margins among ten selected noisy wrong
releases and three exact controls. The last two wrong releases share
a seed. Exclude the step crossing the boundary and its intact parent.

| Map applied to each repeat | Positive among wrongs | Costs on three exact controls in 685 order |
|---|---:|---|
| Identity | 2/10 | 14, 86, 52 |
| Sign with zero retained | 0/10 | −2, −8, −9 |
| Signed square | 1/10 | −11258, −410, 6102 |

Signed square improves the local sign on 6760101 but loses it on
both previously positive noisy cases and two controls. These are
fixed-input path comparisons. No receiver delivery or regression
measurement and no estimate of prevalence.

After [685](repeats685-results.md#reproduction) run
`python3 -B "$p/shape798.py" "$d/685"`. Expect exact integers as
above, agreement in both search directions and independent re-encoding.
