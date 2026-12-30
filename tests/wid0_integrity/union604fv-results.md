# 604fv · A 17-bit error outranks the restored word

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Frozen comparison](front604fu-results.md#next-check-604fv) ·
[Probe](union604fv.py) · [Checks](test_union604fv.py)

**On 4808152 the correct word returns to the list, then loses
on both scores to one rival.** The rival has 17 wrong bits. It
occurs 18 times with native phase compensation and 17 without,
including 13 agreements on identical training. The correct word
occurs twice, both native. With held-out gain fitting the rival
also leads by 59.517 correlation energy units. Any strictly
increasing combination of those two scores favors that rival.

## December 30 clarification

Counts combine two correlation frames. Every gain score here
uses the native phase-compensated correlations, including scores
for flat proposals. In the native-only comparison the same
rival dominates. Counting each training label at most once per
word gives 22 rival labels versus 2 correct labels. The two
measures share observations and related neighbour fits.
They cannot be treated as independent confirmations. Only the
gain fit excludes the scored fold. The proposal list, path
selection and tracking use the full signal.

The [term breakdown](terms604fw-results.md) gives each fold's
contribution. The probe now asserts both ranks, all four counts
per word, the 17-bit distance and score difference. [604fx](bounds604fx-results.md)
tests the effect of changing the gain model itself.

## Six matched observations

Use each receiver's same stored word 2 correlations, original
selection and 1,536 paired training paths. Count native and
flat occurrences additively, so each union contains 3,072
occurrences. Recompute the undominated set over distinct words.
Ranks are one plus the number strictly ahead. The last column
counts changes relative to [604fu](front604fu-results.md).

| Seed | Distinct native / flat / union | Truth occurrences | Union ranks by count / gain | Survivors | Added / removed |
|---|---|---:|---|---:|---|
| 4800329 | 126 / 139 / 176 | 1,284 | 1 / 7 | 4 | 0 / 0 |
| 4909562 | 125 / 122 / 154 | 493 | 2 / 3 | 3 | 0 / 0 |
| 4808152 | 136 / 130 / 170 | 2 | 88 / 2 | 5 | 1 / 1 |
| 4802150 | 1 / 1 / 1 | 3,072 | 1 / 1 | 1 | 0 / 0 |
| 4902794 | 90 / 73 / 113 | 1,345 | 1 / 1 | 1 | 0 / 0 |
| 4905700 | 1 / 1 / 1 | 3,072 | 1 / 1 | 1 | 0 / 0 |

On 4808152 the native-only comparison also drops truth, ranked
65th by count and second by gain. The flat list lacks it. The
union trades a 26-bit error for a 25-bit error. Its five remaining
words are all wrong. All three earlier exact singletons survive.
The two known ambiguous sets still contain truth. No receiver
output changed. The failure concerns ranking and proposal
coverage on selected synthetic words, with no rate estimate.

## Reproduce

Use the [604fu environment](front604fu-results.md#reproduction)
and the same optional export arguments. From tests/wid0_integrity run

~~~sh
python3 -B -m unittest test_union604fv test_front604fu
python3 -B union604fv.py
~~~

All six unit tests passed. The analysis reused the six 604fu
observations. The public command regenerates them and checks
the original counts. No new signal panel or ARM request.

## Next check 604fw

Sindri · P0 I01 / R03. Which part of the native gain score gives
the 17-bit rival its advantage? Separate the center and all active
side fingers, the fit term and gain penalty, and the four held-out
folds. Check the full score to 1e−8. Compare the center-only score
with the original across all six unions. Keep counts unchanged.
Require truth in every undominated set, no incorrect singleton and
all three exact singletons retained. If that fails, test exclusion
of each held-out fold as a diagnostic of concentrated evidence.
No threshold tuning or output changes.
