# 604gy · An 18-bit rival excludes the correct word at every positive gain scale

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](merge604gx-results.md#next-check-604gy) · [Analysis](scales604gy.py)
· [Tests](test_scales604gy.py)

**Reject gain scaling for 4801458.** The same wrong word beats
truth on fit and uses less estimated gain energy in both views.
It has at least as many votes as truth in all three lists.
No positive scale through one keeps truth. The other three
inputs retain their sole correct survivor throughout the range.

## Why changing scale fails

Use the [604gx](merge604gx-results.md) lists and votes, with
the original finger selection for every score. Each score is
sF − s²P where F is the fit and P the estimated gain energy.
Divide the truth-minus-rival margin by s for s > 0. This gives
ΔF − sΔP. For the common rival, identified by the full word,
both intercepts are negative and both slopes are negative.

| View | ΔF | ΔP | Margin at s = 1 |
|---|---:|---:|---:|
| Native | −170.292 | 94.408 | −264.700 |
| Flat | −146.110 | 117.836 | −263.946 |

A second, 19-bit rival always excludes truth in the original
list. Its vote ties truth at one. It no longer has enough
support in either union. The most frequent wrong word at
index 877 differs from the common 18-bit rival.

## All lists and all boundaries

The table gives results for 4801458 in each view. Each union
includes the original agreements. New wrongs count distinct
survivors at any scale absent from the original full-scale
frontier in that view. The survival intervals below require
the true word to remain undominated.

| List | Votes truth / 18-bit rival | Comparisons | Interval | Survivor count | New wrongs |
|---|---:|---:|---|---:|---:|
| Original | 1 / 9 | 35 | Empty | 3 | 0 |
| Selected union | 2 / 9 | 40 | Empty | 4 | 1 |
| Shifted union | 11 / 11 | 10 | Empty | 4 | 1 |

On 4900523 require sole survival against 14, 19 and 21 rivals
respectively. All pass throughout (0, 1] in both views. On
4801793 and 4904566 there is no other agreed word. No wrong
singleton occurs on any of the four inputs. No message was
changed. These lists reuse observations inspected in 604gt.
The test provides no delivery or field error rate.

Intersect affine half-lines using exact fractions of the
computed floating-point totals. A rival with more votes must
score strictly below truth for retention. Equal votes permit
a tie. For sole survival, truth needs at least as many votes
as every rival and must strictly outscore each equal-count
rival. Compute a survival interval for every word. At every
positive boundary and every intervening midpoint independently
reconstruct the survivors by sorting support groups. Reject
any disagreement. This covers changes in membership including
isolated ties. It does not model error in the observed inputs.

## Reproduction

Use [604gt setup](disjoint604gt-results.md#reproduction).
This analysis reused stored observations. The standalone
script reconstructs the same word lists. Require exact counts,
intervals and signed margins within 0.001. Eleven targeted
tests passed, including direct all-pairs comparisons at crossings.

~~~sh
python3 -B -m unittest test_scales604gy test_merge604gx test_bounds604fx test_terms604fw
python3 -B scales604gy.py
~~~

## Next check 604gz

Sindri · P0 I01 / R03. On the same candidates compare truth
and each rival twice, holding their estimated gain common
within each comparison. First fit from truth, then from the
rival. Check whether the 18-bit rival still wins against
truth's own fit. Separate the contribution from refitting
on identical labels. Test the symmetric average against every
rival in all three arms and the two views. Require truth to
beat each rival strictly on all four cases. Diagnostic only.
