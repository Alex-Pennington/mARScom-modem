# 604hc · A common spectral score separates the fitting lists

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary feasibility

[Plan](rank604hb-results.md#next-check-604hc) · [Analysis and frozen weights](power604hc.py)
· [Tests](test_power604hc.py)

**One frequency weighting gives a minimum correct-word lead
of 25.543 across 248 comparisons.** Only two signals have
rivals. Twelve fitted weights on those two signals present
a high risk of overfitting. The controlled transfer check below
is essential. This result measures proposal ordering only.

## One weight vector across arms, words and views

At each of 40 symbol times, take the candidate label's complex
correlation at each original finger and zero unselected pairs.
For each finger apply a unitary length-40 DFT across symbols.
Sum squared magnitudes over fingers. Average the powers in
bins k and 40−k for k = 1…19 and keep bins 0 and 20 separately.
Thus each score is a weighted sum of 21 features. No channel
estimate or choice of weights is fitted per word.

Pool distinct rival identities from original, selected and
shifted lists within a signal. Keep the two views separate.
Require each weight nonnegative and all weights to sum to one.
Maximize the smallest truth-minus-rival score. Apply the
[lower and upper bound check](blend604ha-results.md) with
frequency features as columns. The bounds are 25.5431662221432
and 25.5431662221433, rounded. The fixed vector in `frozen()`
uses ten decimal places then normalizes once.

| Signal | View | Rivals | Common minimum | Best if fitted separately |
|---|---|---:|---:|---:|
| 4801458 | Native | 99 | 25.543 | 48.553 |
| 4801458 | Flat | 99 | 25.543 | 33.614 |
| 4900523 | Native | 25 | 25.543 | 173.693 |
| 4900523 | Flat | 25 | 25.543 | 158.137 |

The 4801793 and 4904566 lists have no competitors. Giving
all weight to DC fails 30 of 248 comparisons. Equal weighting
of DC and ±1 fails 32. Mean power over the full 40 bins fails
70. Summing all powers matched input energy. The frequency
bins here describe the masked correlation sequence. They
do not establish physical Doppler or independent evidence.

## Reproduction

Use [604ha setup](blend604ha-results.md#reproduction).
These checks used saved 604gt data. The standalone analysis
reconstructs the inputs. Require counts, the optimum within
1e−6 and the frozen vector's lead within 1e−5 of the optimum.
All 15 targeted tests passed, including an independent cosine
quadratic sum and single-frequency controls.

~~~sh
python3 -B -m unittest test_power604hc test_rank604hb test_blend604ha test_common604gz test_scales604gy
python3 -B power604hc.py
~~~

## Next check 604hd

Sindri · P0 I01 / R03. Freeze `frozen()` before sampling.
Use 604fu selection with salt 604hd, one new signal per
stock outcome and draw order, excluding documented seeds
through this commit. Use the original shared list at word
index 2. Compare the frozen score with original fold-excluded
gain on both views. Require a unique common correct leader,
no paired exact loss, no shared wrong and preserved original
singletons. Abstain on ties within 1e−8. Report missing truth
separately. Evaluate the ten earlier 604fy observations as
secondary diagnostics, with no tuning and no pooling.
