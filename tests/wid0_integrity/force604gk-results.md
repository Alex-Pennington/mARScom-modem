# 604gk · A higher-scoring wrong word agrees with both forced labels

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary bound

[Plan](offsets604gj-results.md#next-check-604gk) · [Probe](force604gk.py)
· [Tests](test_force604gk.py) · [Metric definitions](symbols604ge-results.md)

**Stop corrections confined to 17 and 33 on 4801966.** With
both transmitted labels forced, a legal 40-bit word with 27
errors beats truth by 353.562 native and 336.992 flat. Each
winner differs from its original 25-bit wrong word in just
two bits. Truth and the rival use the same two forced labels.
No change in the local scores at those two symbols can reverse
their order while all other bit scores stay fixed.

This rules out more than the [tested side selections](offsets604gj-results.md).
It leaves open changes that affect other positions, training,
tracking or the scoring objective. This diagnostic uses exact
training and transmitted labels. It cannot release a word.

## 4801966 at fixed original observations

Each row shows the best legal closed path with the indicated
label constraints. Margins use the original scores, truth minus
that path. The bit metric chooses the path. The direct symbol
metric is a separate pairwise comparison.

| Correct labels required | Native / flat errors | Native bit | Flat bit | Native direct | Flat direct |
|---|---|---:|---:|---:|---:|
| None | 25 / 25 | −822.015 | −803.146 | −75.441 | −91.006 |
| 17 | 21 / 21 | −576.233 | −596.362 | +121.096 | +103.934 |
| 33 | 17 / 17 | −537.608 | −552.368 | +390.379 | +357.403 |
| Both | 27 / 27 | −353.562 | −336.992 | +281.069 | +279.882 |

A smaller deficit can coincide with more wrong bits. The
one-position winners differ in 22 or 24 bits from the original
output. Equal distances between frames do not establish identity.

## Locality and tie checks · December 30

At fixed training and correlations a selection change at symbol
17 changes only its two soft bits. Changing the correlations
themselves can affect neighbouring gain fits up to eight symbols
away. The bound applies only when all other soft inputs are fixed.

The bonus calculation now checks strict separation inside the
truth-matching class. It subtracts 1e−5 in the direction of truth
from every unforced soft bit and requires the constrained output
to remain correct. A tied alternative would then win. An ambiguous
or insufficiently separated class is rejected. The four thresholds
on 4808102 did not change. A synthetic positive threshold and a
tied class are covered in the tests. Only the specified common
signed increments were evaluated. [604gm](extent604gm-results.md)
checks all choices of up to three symbols on 4801966.

## Other nine matched inputs

On 4808102 constraining symbol 17 alone or both positions
restores truth in both frames. Constraining 33 alone retains
the 26-bit error. The boundary for adding the same signed
increment toward truth to each selected soft bit is 148.780102
native and 105.569187 flat, for 17 alone and both. The code
checks each threshold at ±1e−5. No claim at equality.
These are correlation score units with no noise normalization.
On 4808152 both constraints still leave 22 wrong bits in each
frame. All seven previously correct exact-training controls
remain correct, as expected when truth is feasible.

## Bound and reproduction

For each selected coded bit set the correct sign and a magnitude
M equal to twice the sum of absolute unforced soft values plus
one. One violation loses 2M, more than the maximum advantage
elsewhere. Run the original closed-path recursion and re-encode
the returned word. Check the forced labels, score contributions
of zero at those positions and monotonicity as constraints are
added. The negative original gap against a matching rival is
itself a witness even without an optimality claim.

For the bonus check, partition competitors by their selected
labels. In each competing assignment with k differing bits,
an increment t reduces the best rival's advantage by 2kt.
Take the maximum positive advantage divided by 2k. All four
or sixteen assignments are accounted for, including the
truth-matching class checked by the constrained decode.

Use [604fy setup](frames604fy-results.md#reproduction) and
optional export checks. This run used the ten stored inputs.
Require exact counts and margins within 0.001. All 15 targeted
checks passed.

~~~sh
python3 -B -m unittest test_force604gk test_offsets604gj test_geometry604gi test_center604gh test_symbols604ge
python3 -B force604gk.py
~~~

## Next check 604gl

Sindri · P0 I01 / R03. On 4801966 bound the spatial extent
of a possible correction. Preserve the two required labels,
then constrain one more symbol at each of the 38 remaining
indices. Check whether any third position permits the correct
word in both frames. Independently rescore every surviving
witness using the original bit metric. If none works, seek a
compact set of witnesses that covers all choices. Run 4808102
as a positive control. No selection based on these oracle tests.
