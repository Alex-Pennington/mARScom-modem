# 604hk · Within-signal comparison admits a narrow positive margin

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary feasibility

[Plan](earlier604hj-results.md#next-check-604hk) · [Analysis](within604hk.py)
· [Tests](test_within604hk.py)

**Weights (1, 48, 19) / 68 put the correct word ahead in six
selected comparisons.** The largest possible minimum lead is
37/68 of one paired recurrence. One change in the middle count
can exceed this margin. The weights were fitted to the same
comparisons and 56 eligible rivals remain untested. This cannot
establish a blind improvement.

## Selection and checks

Use the four [604hj](earlier604hj-results.md) signals with both
correct and wrong shared words. Include each most frequent wrong
word and all wrong leaders within 1e−8 of the best [gain score](held604ft.py)
among wrong words with at least four shared votes, separately in
each view. Both views gave the same unique leader per signal.
Deduplicate by full word. On 4902794 two distinct errors have
the same bit count.

| Row | Signal | Rival source | Wrong bits | Votes | Paired recurrences | Correct minus rival |
|---|---|---|---:|---:|---|---|
| 1 | 4902794 | Votes | 16 | 194 | 21, 17, 19 | −9, −3, 10 |
| 2 | 4902794 | Gain | 16 | 4 | 2, 4, 4 | 10, 10, 25 |
| 3 | 4808102 | Both | 23 | 660 | 33, 10, 15 | −11, 1, 0 |
| 4 | 4904698 | Both | 22 | 94 | 4, 12, 7 | 27, 15, 14 |
| 5 | 4904735 | Votes | 23 | 350 | 7, 6, 7 | 8, 1, −1 |
| 6 | 4904735 | Gain | 19 | 9 | 0, 7, 4 | 15, 0, 2 |

The new measurements used source indices 1043, 1047, 1165
for row 2 and 551, 640, 920 for row 6. At each index require
the original pair and count single training edits preserving
the full word by a strict path lead above 1e−8 in both views.
No edit ties occurred. The other measurements reuse 604hj.

## Checkable bound

Taking the dot product of each final column triple with
(1, 48, 19) gives 37, 965, 37, 1013, 37 and 53. Divide by
68 for the achieved margins. For an upper bound, average the
triples in rows 1, 3 and 5 with weights (31, 79, 162) / 272.
Every coordinate equals 37/68. No convex weighting of the
coordinates can give every row more than this average. The
code verifies both bounds using exact fractions.

In table order by distinct signal, 28, 30, 1 and 46 wrong
words lack four votes. Among eligible words 15, 18, 0 and 23
more were outside this comparison. Two other 604hj inputs
lack the reference and four have no shared wrong rival.
Ranking cannot repair an absent word.

## Reproduction

Use [604ha setup](blend604ha-results.md#reproduction). All
16 targeted tests passed. This analysis used saved observations
and checked the earlier source identities. The standalone command
rebuilds the four inputs and checks every count from scratch.

~~~sh
python3 -B -m unittest test_within604hk test_earlier604hj test_source604hi test_challenge604hh test_recur604hg test_blend604ha
python3 -B within604hk.py
~~~

## Next check 604hl

Sindri · P0 I01 / R03. Freeze (1, 48, 19) / 68 and challenge
it on the remaining 56 eligible wrong words of these four
signals. Keep the same ranks and path tolerance. Require
strict victory over all rivals. Check unperturbed sources and
classify ties. If the weights fail, certify whether any common
nonnegative weighting can succeed on the expanded comparisons.
Report full-word identities by public source index and count
omissions. Use saved data without creating signals.
