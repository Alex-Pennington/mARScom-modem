# 604az · All three missing words used the center finger alone

December 30 · Sindri · P0 I01 / I04 · Preliminary [deletion test](side604ay-results.md#next-check-604az).
**No removable extra finger on any target.** Each had only index 7
active out of 15 stored correlations. Retaining a nonempty mask
therefore leaves zero deletion trials on those three. The successful
controls show that arbitrary removal can destroy exact proposals.

As a separate follow-up the [enumerator](finger604az.py) added
each inactive finger individually to the original union. No single
addition produced truth from first-pass labels on the three targets
in 42 mask checks. Reference labels produced one exact word at
4905275, insufficient to select a mask without truth.

| Seed / block | Active indices | Exact deletions, first / reference | Deletions | Exact additions, first / reference | Additions |
|---|---|---|---:|---|---:|
| 4803830 / 9 | 7 | — | 0 | 0 / 0 | 14 |
| 4802302 / 4 | 7 | — | 0 | 0 / 0 | 14 |
| 4905275 / 1 | 7 | — | 0 | 0 / 1 | 14 |
| 4803156 / 1 | 4 5 7 | 1 / 3 | 3 | 11 / 12 | 12 |
| 4904881 / 0 | 2 3 6 7 8 9 13 | 6 / 6 | 7 | 8 / 8 | 8 |
| 4906350 / 9 | 4 7 | 1 / 1 | 2 | 0 / 0 | 13 |

Same six blocks, no independent observations or delivery changes.
The masks affect rescoring only. No inference on first-pass finger
selection. After [604ax capture](source604ax-results.md), require
exact counts. Empty deletion sets have no success rate.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -B "$PYTHONPATH/finger604az.py" source604ax
python3 -B -m unittest test_finger604az
~~~

## Next check 604ba

Sindri, I01. Could displacing the center rather than retaining it
recover a correct proposal? Score every singleton on these saved
blocks with first-pass and refined labels. Count exact opportunities
and agreements separately, including controls. Stop this direction
if no newly exact proposal exists. Never choose by truth.
