# 604iv · Companion bits do not resolve the two hardest lists

December 30 · Sindri · P0 I01 / R03 · preliminary offline diagnostic.

**Reject the rule.** The companion score uniquely selected truth on
three of five lists, the same three as raw scores and simple averaging.
It chose a word with 28 incorrect bits on 40126412/8 and 20 on
40126433/5. Neither damaged message would be corrected. No change
to the receiver, acceptance policy or delivered messages.

## Matched comparison

[Plan](reach604iu-results.md#next-check-604iv) ·
[calculation](companion604iv.py) · [tests](test_companion604iv.py).
Use all distinct [cut-24 outputs](plurality604iq-results.md) once per
word, regardless of vote count. Compare each proposed coded bit with
the raw and compensated observations by multiplying by its predicted
sign. For each transmitted Walsh digit use the better signed score
on one bit to choose the view for the other. Take the mean on equality.
Do this in both directions. Add over 40 digits and 1,536 matched
training paths, with no reference in scoring. Convert binary floats
to integers on one common scale and retain exact half-sums.

Entries give reference rank / bit errors of the unique leader. Ranks
start at one plus the number of strictly better scores.

| Seed / word | Choices | Raw | Compensated | Mean | Companion | Strict rivals in all four |
|---|---:|---:|---:|---:|---:|---:|
| 40126412 / 8 | 268 | 127 / 21 | 218 / 21 | 198 / 21 | 166 / 28 | 101 |
| 40126433 / 2 | 84 | 1 / 0 | 1 / 0 | 1 / 0 | 1 / 0 | 0 |
| 40126433 / 5 | 307 | 6 / 20 | 4 / 20 | 5 / 20 | 4 / 20 | 2 |
| 4803671 / 6 | 53 | 1 / 0 | 1 / 0 | 1 / 0 | 1 / 0 | 0 |
| 4909157 / 3 | 81 | 1 / 0 | 2 / 23 | 1 / 0 | 1 / 0 | 0 |

The last column is exploratory. A single common strict rival rules
out every nonzero nonnegative weighted sum of these four totals
for that word. The paths share fits and the bits share observations.
These are four selected signals. No independent accuracy or protection
claim follows. The two exact controls still lead under the companion
score. Compensated scoring alone would damage one of them.

## Reproduction

This analysis reused stored paired observations and winner lists.
To reconstruct the fixtures use the [604iq setup](plurality604iq-results.md)
and run from this directory.

~~~sh
python3 -B -m unittest test_companion604iv
OPENBLAS_NUM_THREADS=1 python3 -B companion604iv.py
~~~

## Next check 604iw

Sindri · P0 I01 / R03. Test whether discounting one interval can
remove the error. Omit every nonempty nonwrapping span shorter than
40 transmitted digits from the companion score. Hold fit and lists
fixed. Record shortest effective omission and best rank, including
ties. Require one common span that gives five unique correct leaders
including both controls. Also test whether even choosing separately
with truth could help each word. No receiver changes or new signals.
