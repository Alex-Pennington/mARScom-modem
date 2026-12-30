# 604gz · The channel estimate reverses the comparison with the 18-bit rival

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary diagnosis

[Plan](scales604gy-results.md#next-check-604gz) · [Analysis](common604gz.py)
· [Tests](test_common604gz.py)

**Reject averaging the two common-fit margins.** On 4801458
the correct word narrowly beats the [same 18-bit rival](scales604gy-results.md)
when both use the estimate fitted from the correct word. Using
the rival's estimate more than reverses that lead. Averaging
leaves four original rivals ahead in every list and view.
The correct word is known here only for diagnosis.

## What changes with the fit

Let t and r denote the correlations indexed by each word's
labels and g and h their [fold-excluded estimates](held604ft.py).
Sum over the original selected symbol and finger pairs. At
one common gain u, the truth-minus-rival difference is
2 Re((t−r) conj(u)). Its squared-gain penalty cancels.
Averaging the two common-fit margins uses u = (g+h)/2.
The original score difference minus that average is
Re((t+r−g−h) conj(g−h)), summed over the same pairs.

| Truth minus 18-bit rival | Native | Flat |
|---|---:|---:|
| Each word with its own fit | −264.700 | −263.946 |
| Both with the correct fit | +4.606 | +57.922 |
| Both with the rival fit | −333.177 | −343.088 |
| Average of the common-fit margins | −164.285 | −142.583 |
| Effect of separate fitting | −100.415 | −121.364 |
| Of that effect, 20 matching labels | −68.817 | −80.232 |

At those 20 positions the two words index identical observations.
The neighboring labels can still alter the fit. There is no
direct common-fit margin there. This accounts for part of
the deficit. Eliminating that part still leaves the rival ahead.

## All rivals

Counts below are strict losses in native / flat order. The
three lists use the [604gx pairing](merge604gx-results.md).
Each row compares the reference separately with every other
word. No absolute margin was within 1e−8 of zero.

| Input and list | Rivals | Own fits | Correct fit | Rival fit | Average |
|---|---:|---:|---:|---:|---:|
| 4801458 original | 35 | 4 / 4 | 1 / 0 | 10 / 9 | 4 / 4 |
| 4801458 selected | 74 | 5 / 5 | 1 / 0 | 14 / 13 | 5 / 5 |
| 4801458 shifted | 75 | 6 / 6 | 2 / 1 | 15 / 13 | 5 / 5 |
| 4900523 original | 14 | 0 / 0 | 0 / 0 | 2 / 1 | 0 / 0 |
| 4900523 selected | 19 | 0 / 0 | 0 / 0 | 2 / 1 | 0 / 0 |
| 4900523 shifted | 21 | 0 / 0 | 0 / 0 | 2 / 1 | 0 / 0 |

The common losses on 4801458 differ from truth by 11, 18,
18 and 19 bits, verified by full word identity. Even the
correct fit loses one original native comparison by 3.137.
The two stock-exact inputs have no competing word. Pairwise
averages need not give a transitive ordering. This is an
offline mechanism check on stored observations, with no
receiver decision or delivery change.

## Reproduction

Follow [604gt setup](disjoint604gt-results.md#reproduction).
Require exact counts and signed margins within 0.001. All
14 targeted tests passed. The script reconstructs the four
inputs. This run reused their saved observations.

~~~sh
python3 -B -m unittest test_common604gz test_scales604gy test_merge604gx test_bounds604fx test_terms604fw
python3 -B common604gz.py
~~~

## Next check 604ha

Sindri · P0 I01 / R03. For each input and arm use a single
convex combination of its candidate gain fits with the same
weights in both views. Maximize the worst truth margin across
every rival and both views. Check the upper bound with rival
weights and the lower bound with direct gain reconstruction.
Contrast with uniform and vote-weighted fits and repeat the
feasibility calculation without the correct word as a donor.
A positive bound is diagnostic and cannot choose weights
without the known answer. Preserve all singleton controls.
