# 604gg · Two flat-frame comparisons require incompatible score weights

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](pool604gf-results.md#next-check-604gg) · [Bounds](mix604gg.py)
· [Tests](test_mix604gg.py) · [Metric interpretation](symbols604ge-results.md#interpretation-clarified-december-30)

**Reject a common mixture.** At fixed training index 1152, the
direct score weight must exceed about 0.859896 to put the true
word first on 4808102 in the flat frame. Keeping the previously
correct 4904698 comparison needs a weight below about 0.069301.
The conflict persists even if the two frames can use separate
weights. No setting was applied to the receiver.

## Two limiting comparisons

For a rival let B be half the bit margin and D the direct symbol
margin, both truth minus rival. The factor of two aligns the
scales when symbol scores separate additively into bit scores.
The mixture margin is (1 − a)B + aD for 0 ≤ a ≤ 1. Every
required margin must be strictly positive.

| Seed | Rival index | Wrong bits | B | D | Necessary condition |
|---|---:|---:|---:|---:|---|
| 4808102 | 1,477 | 23 | −132.895075 | +21.652838 | a > 0.8598956295 |
| 4904698 | 951 | 22 | +15.868543 | −213.110426 | a < 0.0693013129 |

The bounds are rounded. Rival indices start at zero in the
sorted [604gf comparison pool](pool604gf-results.md) excluding
the transmitted word. The two inequalities alone preclude a
solution. Ties at a crossing would fail the strict criterion.

## Scope

Preserve all 18 native and 20 flat strict bit wins at four
fixed indices. Also require strict direct-ranking repairs at
index 1152 for both 4808152 and 4808102 in both frames. This
index was identified in 604gf. The analysis describes the same
ten signals and gives no independent validation. On 4801966
the correct word is absent and no score on this list can win.

| Frame | Lower constraints | Upper constraints | Feasible interval |
|---|---:|---:|---|
| Native | 41 | 0 | (0.8586971265, 1] |
| Flat | 52 | 3 | Empty |
| Both | 93 | 3 | Empty |

All other required comparisons are strictly positive at both
endpoints. The native interval is conditional on these lists
and gains. The flat loss is a ranking diagnostic on an already
wrong stock message. No exact delivery was lost or gained by
this analysis. Neither an ARM candidate nor a breakthrough.

## Reproduction

Use the [604fy setup](frames604fy-results.md#reproduction) with
optional export arguments. The run reused the paired arrays.
The [604fx solver](bounds604fx.py) verifies strict inequalities
using exact fractions of the computed floating-point margins.
It checks the limiting rivals by identity and the contradiction
using just those two rows. Require exact counts, bounds within
1e−9 and margins within 0.001.

~~~sh
python3 -B -m unittest discover -p 'test_*.py'
python3 -B mix604gg.py
~~~

## Next check 604gh

Sindri · P0 I01 / R03. Return to [4801966](teacher604gd-results.md).
Its exact-training comparison still loses with direct symbol
scoring. On the same ten stored inputs remove off-center
selections from the exact-training replay only. Compare the
stock mask with center only, and on 4801966 remove +2 or +7
separately. Check native and flat words by identity, direct and
bit margins against the original wrong output, and all seven
previous exact-training successes per frame. Require the correct
4801966 word in both frames with no lost exact controls before
pursuing mask changes. If the center alone still fails, distinguish
gain-estimation error from corrupted observations at symbols
10–19. No reference-based delivery or repeat signal panel.
