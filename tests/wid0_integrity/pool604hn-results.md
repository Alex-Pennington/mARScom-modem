# 604hn · Pooling neighboring sources still selects wrong words

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](overlap604hm-results.md#next-check-604hn) · [Analysis](pool604hn.py)
· [Tests](test_pool604hn.py)

**Reject equal pooling.** On 4904735 the 23-bit and 26-bit
errors survive 87 and 78 paired edits versus 75 for the
correct word. Excluding known training words or counting
each chosen source only once leaves both defeats intact.
These comparisons exclude 4808102. They reuse three
previously inspected signals.

## Matched comparisons

Use the three original [604hi ranks](source604hi-results.md)
and their immediate matching neighbors as in [604hm](overlap604hm-results.md).
Compare the original three counts summed out of 120 and all
nine summed out of 360. A positive difference favors the correct
word. The last column removes edited words among the original
1,536 training options from each numerator and denominator
according to their recorded outcome.

| Signal | Rival first index | Wrong bits | Original lead | Pooled correct / rival | Pooled lead | Removing known words, correct vs rival |
|---|---:|---:|---:|---|---:|---|
| 4902794 | 12 | 16 | −2 | 179 / 125 | +54 | 179/360 vs 125/360 |
| 4904698 | 13 | 22 | +56 | 269 / 75 | +194 | 269/359 vs 74/359 |
| 4904735 | 0 | 27 | +5 | 75 / 69 | +6 | 75/356 vs 68/357 |
| 4904735 | 14 | 23 | +8 | 75 / 87 | −12 | 75/356 vs 87/359 |
| 4904735 | 23 | 18 | +13 | 75 / 44 | +31 | 75/356 vs 44/360 |
| 4904735 | 67 | 19 | +17 | 75 / 16 | +59 | 75/356 vs 16/360 |
| 4904735 | 160 | 20 | +7 | 75 / 39 | +36 | 75/356 vs 39/360 |
| 4904735 | 218 | 26 | −2 | 75 / 78 | −3 | 75/356 vs 78/357 |

Of eight available comparisons, both orders win six. Pooling
repairs the ordering on 4902794 but loses it at 4904735/14.
At 4904735/67 and /218 only seven distinct sources fill nine
positions. Counting them once gives 15/280 and 62/280.
All other table rows use nine different sources per word.

**Missing comparison.** The 16-bit error at 4902794/316
has four matching sources. The last quartile has no later
neighbor. The planned nine positions cannot be formed.
Wrapping that position to the first source as a sensitivity
check gives 30/360 against 179/360, with no known edits.
Its original lead for truth is 45. Counting each of four
sources once gives 13/160 for the rival. This case is
excluded from the primary eight. No receiver changes.

## Reproduction

Use [604hl setup](wider604hl-results.md#reproduction).
Reuse original counts and calculate only new source edits.
The standalone command also verifies all baseline counts.
Require exact results. All 13 targeted checks passed.

~~~sh
python3 -B -m unittest test_pool604hn test_overlap604hm test_within604hk test_earlier604hj test_source604hi
python3 -B pool604hn.py
~~~

## Next check 604ho

Sindri · P0 I01 / R03. On the same four 604hl signals compare
all 167 original shared rivals including those below four votes.
Test phase consistency across time independently of recurrence.
Normalize each selected complex correlation to unit magnitude
and use pairs with the same finger selected at both ends.
For lags 1 through 8 take the magnitude of the mean phase
product within each lag, then average the eight magnitudes.
Compare to the corresponding mean real part and the existing
gain score in each view. Require strict first place in both
views on every signal, with ties within 1e−8 failing. If equal
weights fail, bound any common nonnegative weighting of the
eight magnitudes. No waveform generation or receiver changes.
