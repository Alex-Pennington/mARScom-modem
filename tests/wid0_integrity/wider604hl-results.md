# 604hl · Two rivals on one signal rule out strict recurrence ranking

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan and frozen weights](https://github.com/Alex-Pennington/mARScom-modem/blob/6881e8c770454ab3989e5c7d8f39fe7f77de2d69/tests/wid0_integrity/within604hk-results.md)
· [Analysis](wider604hl.py) · [Tests](test_wider604hl.py)

**Reject the frozen weighting and any common nonnegative
reweighting of the three counts.** The frozen score won 57 of
62 comparisons, lost five and tied none. All five defeats came
from the 56 additional rivals. The four signals were previously
inspected. These are dependent comparisons between proposed
words, with no change to delivered messages.

## Smallest obstruction on 4808102

At each rank count the training edits for which both views
retain the same entire word. Source IDs below are zero-based
first shared indices, distinct from the three sampled ranks.

| Word | Votes | Paired counts | Correct minus rival |
|---|---:|---|---|
| Correct | 113 | 22, 11, 15 | — |
| 23-bit error at 0 | 660 | 33, 10, 15 | −11, 1, 0 |
| 16-bit error at 4 | 127 | 7, 14, 15 | 15, −3, 0 |

Three times the first difference plus the second gives
(−18, 0, 0). Taking its dot product with any nonnegative
weight vector gives at most zero. Two strict wins would make
the result positive. The third count alone reaches a minimum
margin of zero, so even weights chosen for this signal alone
cannot resolve all ties. The other three signals admit separate
positive minima of 10 on 4902794, 27 on 4904698 and 5 on 4904735.

## All losses under (1, 48, 19) / 68

| Signal | Source | Wrong bits | Votes | Paired counts | Margin × 68 |
|---|---:|---:|---:|---|---:|
| 4808102 | 4 | 16 | 127 | 7, 14, 15 | −129 |
| 4904735 | 0 | 27 | 283 | 5, 9, 9 | −143 |
| 4904735 | 23 | 18 | 24 | 3, 10, 2 | −56 |
| 4904735 | 160 | 20 | 13 | 6, 10, 5 | −116 |
| 4904735 | 218 | 26 | 7 | 7, 6, 17 | −153 |

The best common minimum is **−68/83**. Weights (11, 53, 19) / 83
attain it. To check the upper bound take the differences
(−9, −3, 10), (−11, 1, 0) and (8, 1, −11) at 4902794/12,
4808102/0 and 4904735/218. Their weighted average with
(151, 19, 162) / 332 equals −68/83 in every coordinate.
The script checks both bounds using exact fractions.

## Sensitivity to one count

At the third rank on 4808102 the correct word and the two
limiting rivals all have 15 recurrences. Reducing either
rival's count to 14 would leave the other tied at 15. The
third rank alone would still fail strict separation. Refitting
all three weights for that signal would instead give a positive
optimum of 5/9 if source 0 changed or 1/5 if source 4 changed.

Across all four signals the three rows of the upper bound
come from different signals. Changing one recurrence count
of a single word by one, including a reference count, affects
at most one of these three rows. Its weight is at most 162/332.
The resulting common optimum cannot exceed
(−272 + 162) / 332 = −55/166. These are counterfactual
changes to individual counts. A source change can move
multiple counts, as [604hm](overlap604hm-results.md) shows.
The result covers linear, nonnegative weights on these sampled
ranks. Other decision rules remain open.

## Reproduction and limits

Use the [604hk setup](within604hk-results.md#reproduction).
This run reused the ten previously measured words including
four references. The standalone command also rechecks those.
Each new word has three [source ranks](source604hi-results.md)
and 40 paired training edits per rank. Keep the masks fixed.
Use the [original closed-path solver](closed604gq.cpp) with
a signed shift of 1e−5 per coded bit toward and away from the
tested word. Any other path differs on at least one coded bit,
so surviving the adverse shift certifies a lead above 1e−8.
Losing even with the favorable shift certifies a loss. Check
undecided comparisons with [best other path](training604he.py).
All original sources were strict wins. No edit ties occurred.

~~~sh
python3 -B -m unittest test_wider604hl test_within604hk test_margin604go test_agreement604gq
python3 -B wider604hl.py
~~~

All ten targeted checks passed. Require exact counts and bounds.
There are 105 additional shared rivals below four votes on these
four signals. The other six 604hj inputs either lack truth or
lack a shared wrong rival. No claim about those cases follows.

## Next check 604hm

Sindri · P0 I01 / R03. On 4808102 retain the three words above.
Check whether their paired recurrences revisit original training
words or reuse an edit across sources. Count exact overlaps and
test strict separation using only unseen edits, normalized by
remaining opportunities. As a separate paired control move every
selected rank by one matching source earlier or later, changing
neither the words nor the order of edits. Keep the original
indices as baseline. Require strict worst-case separation across
all three source choices, without selecting a favorable shift.
