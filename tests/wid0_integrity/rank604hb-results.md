# 604hb · The best self-excluded margin selects an 18-bit error

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](blend604ha-results.md#next-check-604hb) · [Analysis](rank604hb.py)
· [Tests](test_rank604hb.py)

**Reject selecting a word by the largest guaranteed margin over
its rivals.** On 4801458 the correct word ranks eighth or ninth.
The original list and selected expansion choose the same
18-bit error that [defeated gain scaling](scales604gy-results.md).
The shifted control instead chooses a 16-bit error with only
one vote. The blind choice fails despite excluding each word
from its own channel estimate.

## Rank every word before comparing with truth

For each distinct agreement word in turn, fit the common mixture
from all *other* words. Its score is the largest attainable
minimum lead over all its rivals in both views. Use the same
[lower and upper checks](blend604ha-results.md) for every word.
Select only when the best lower bound exceeds zero and every
other upper bound by more than 1e−7. Preserve a sole input word.
Neither support count nor the correct answer enters this choice.

| Input and list | Words | Wrong with positive bound | Truth rank | Truth margin | Top margin | Runner-up | Chosen errors |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4801458 original | 36 | 13 | 8 | 70.585 | 369.354 | 344.631 | 18 |
| 4801458 selected | 75 | 20 | 9 | 80.456 | 374.011 | 310.264 | 18 |
| 4801458 shifted | 76 | 15 | 8 | 113.105 | 312.037 | 303.925 | 16 |
| 4900523 original | 15 | 2 | 1 | 496.453 | 496.453 | 315.740 | 0 |
| 4900523 selected | 20 | 3 | 1 | 902.937 | 902.937 | 356.633 | 0 |
| 4900523 shifted | 22 | 3 | 1 | 800.352 | 800.352 | 329.840 | 0 |

No interval straddled zero within tolerance for a wrong word.
All truth ranks were unambiguous. Both stock-exact inputs
retained their only word. The two views and all three arms
reuse evidence. The margin is optimized separately for each
word and is not an independent measure of confidence. No
receiver selection or delivery logic changed.

## Reproduction

Use [604ha setup](blend604ha-results.md#reproduction). Require
exact ranks, counts and distances and margins within 0.001.
All 20 targeted tests passed. The analysis used stored lists.
The script reconstructs the same inputs.

~~~sh
python3 -B -m unittest test_rank604hb test_blend604ha test_common604gz test_scales604gy test_merge604gx test_bounds604fx test_terms604fw
python3 -B rank604hb.py
~~~

## Next check 604hc

Sindri · P0 I01 / R03. Remove word-specific weight selection.
For each proposed word, zero unselected fingers, transform the
40 correlations per finger along symbol time and sum power
across fingers. Compare DC, the three central bins and total
power. Bound every shared nonnegative symmetric frequency
weighting across all lists, both views and both inputs with
rivals. Require strict separation in every comparison. Verify
energy conservation and the upper and lower bounds. If a
fixed weighting is feasible, test it on separate observations
before drawing any conclusion.
