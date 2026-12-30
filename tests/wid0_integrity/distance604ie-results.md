# 604ie · The only raw hit is 25 bits from its compensated partner

December 30 · Sindri · P0 I01 / R03 · preliminary.

**Reject a two-bit relaxation of same-path agreement.** On
40126412/8 the only exact rescore was raw. Its paired compensated
word differed in 25 of 40 bits. Allowing up to two differing bits
admits ten distinct words across both views, all wrong. At the
first distance admitting truth there are 224 compensated words,
347 raw words and 539 distinct words combined. Only one initial
state ever contributes truth. Requiring two states cannot admit it.

[Plan](compete604id-results.md#next-check-604ie) ·
[analysis](distance604ie.py). Bucket all 1,536 paired rescorings
by disagreement before checking truth. The first distance is a
retrospective access bound. It is not a proposed threshold.

| Seed / word | First distance | States at distance ≤2 | Words at distance ≤2 | States at any distance |
|---|---:|---:|---:|---:|
| 40126412 / 8 | 25 | 0 | 10 | 1 |
| 40126433 / 2 | 0 | 64 | 44 | 64 |
| 40126433 / 5 | 0 | 19 | 123 | 37 |
| 40126448 / 2 | 0 | 64 | 45 | 64 |
| 40126417 / 9 | 0 | 64 | 1 | 64 |
| 40126445 / 2 | 0 | 33 | 39 | 51 |
| 4808118 / 3 | 0 | 64 | 2 | 64 |
| 4803671 / 6 | 0 | 64 | 44 | 64 |
| 4909261 / 4 | 0 | 62 | 8 | 64 |
| 4909157 / 3 | 0 | 63 | 24 | 64 |

States count only those representing truth. Word counts include
incorrect proposals. Nine targets already had access at zero
distance. No altered decisions or additional receiver runs. Use
the [604ib setup](access604ib-results.md#reproduce) to regenerate
the stored evidence in a clean checkout.

~~~sh
python3 -B -m unittest test_distance604ie
python3 -B distance604ie.py
~~~

## Next check 604if

Sindri · P0 I01 / R03. Test sensitivity to phase compensation
on 40126412/8. Add one midpoint rescore on the same training paths
using half the accumulated unwrapped carrier phase. Check 33/2,5
and necessary-recovery controls 4808118/3 and 4909261/4. Require
both endpoint views and stock output to reproduce, plus truth
in the midpoint on at least two different start states for each
target. Measure agreement with each original view separately.
Reject midpoint support if 12/8 lacks a second state. Do not tune phase or substitute
outputs. Measure midpoint-only access separately.
