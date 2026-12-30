# 604ir · Removing one digit fails to separate correct and wrong paths

December 30 · Sindri · P0 I01 / R03 · preliminary diagnostic.

**Reject retention as a reliability test.** All five words failed
the separation check. At 40126412/8 the two correct cut-24 paths
remained correct in 19 and 18 of 40 omissions. One path supporting
the 28-bit error retained that error in 36 of 40. At 40126433/5
even the less stable of the two wrong paths outlasted both
correct paths.

## Fixed paths and controls

[Plan](plurality604iq-results.md#next-check-604ir) ·
[analysis](erase604ir.py) · [checks](test_erase604ir.py).
Use the first two unique paths returning truth and the first two
returning the most frequent wrong word in [604iq](plurality604iq-results.md).
Order by training state then rank. The two groups use the same
transmitted digit indices. Set both deinterleaved soft values for
one Walsh digit to zero and find the best closed word again.
Retain only an unchanged unique winner. There were no ties among
the 800 dependent omissions on 20 paths.

| Seed / word | Correct retentions out of 40 | Wrong retentions out of 40 | Lower correct minus higher wrong |
|---|---|---|---:|
| 40126412 / 8 | 19, 18 | 16, 36 | −18 |
| 40126433 / 2 | 38, 33 | 34, 29 | −1 |
| 40126433 / 5 | 8, 21 | 31, 39 | −31 |
| 4803671 / 6 | 38, 30 | 35, 36 | −6 |
| 4909157 / 3 | 30, 35 | 31, 17 | −1 |

The frozen requirement was a positive margin on every word.
Two exploratory alternatives also fail. Taking the better of
each pair would favor truth on only three words. Summing both
paths would favor truth on only two. Neither would favor truth
on 40126412/8 or 40126433/5.

The training fit still includes the original observations.
These omissions are sensitivity checks. They are not independent
held-out trials. No signal generation was needed for the analysis.
No payload or delivery changed. Keep nonzero-delay recovery
protected.

## Reproduction

From tests/wid0_integrity use the [604im environment](depth604im-results.md#reproduction).
A clean checkout regenerates the four selected fixtures in
temporary storage. Verify each anchor with an independent exact
trellis calculation before omitting its digits.

~~~sh
python3 -B -m unittest test_erase604ir test_plurality604iq test_interval604io
OPENBLAS_NUM_THREADS=1 python3 -B erase604ir.py
~~~

## Next check 604is

Sindri · P0 I01 / R03. Use the same 20 fixed cut-24 paths.
Test whether the gap between the best and second-best distinct
closed words, normalized by the sum of the 80 absolute soft
values, separates correct from wrong despite the failed digit
count. Include runner-ups from the winning start state. Verify
the first choice and both scores, use zero margin for a tie and
fail closed on zero denominator. Require the weaker correct gap
to exceed the stronger wrong gap on each of the five words.
Reject on any overlap. Use stored observations only. No waveform
sweep, receiver change or fitted threshold.
