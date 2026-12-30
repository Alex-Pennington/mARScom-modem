# 604hm · Reused words do not explain the ranking conflict

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](wider604hl-results.md#next-check-604hm) · [Analysis](overlap604hm.py)
· [Tests](test_overlap604hm.py)

**None of the 360 original edits on 4808102 revisits a training
word.** Across the original and both adjacent choices all
1,080 edited words are distinct. Four of the 720 new edits
match original training words. Dropping them leaves the
best worst-case margin at zero. This does not establish
independence because every edit reuses the same received signal.

## Adjacent sources

At each [604hi rank](source604hi-results.md) move one position
within matching sources for that word. Keep the selected
word, masks, views and 40 bit edits fixed. The last column
drops any edit found in the 1,536 original training words.
Unmarked counts have denominator 40. No ties within 1e−8.

| Shift | Wrong bits | Indices | All paired counts | After removing known words |
|---|---:|---|---|---|
| Original | 0 | 337, 727, 1095 | 22, 11, 15 | 22, 11, 15 |
| Original | 23 | 389, 779, 1149 | 33, 10, 15 | 33, 10, 15 |
| Original | 16 | 368, 740, 1010 | 7, 14, 15 | 7, 14, 15 |
| Earlier | 0 | 336, 724, 1088 | 9, 15, 15 | 9, 15, 15 |
| Earlier | 23 | 388, 778, 1148 | 11, 10, 10 | 11, 10, 10 |
| Earlier | 16 | 303, 669, 989 | 13, 13, 12 | 13, 13, 12 |
| Later | 0 | 342, 733, 1123 | 18, 12, 15 | 18, 12/39, 15/39 |
| Later | 23 | 390, 780, 1153 | 11, 15, 11 | 11/39, 15, 11 |
| Later | 16 | 394, 748, 1015 | 6, 11, 14 | 6, 11, 13/39 |

The [two original differences](wider604hl-results.md) still
preclude strict separation. The third coordinate alone ties
both originals and beats both errors under either shift, with
or without known words. This verifies the zero optimum for
joint strict separation. The three choices pooled with equal
weight give 132, 126 and 105 wins out of 360 for the correct,
23-bit and 16-bit words. This pooling was considered after
inspection. It needs a separate check.

## Reproduction

Use [604hl setup](wider604hl-results.md#reproduction).
The analysis reused original counts and verified overlap by
full word identity. All four revisits matched the recorded
joint outcomes. The standalone command also reconstructs
the original counts. Require exact results. All 13 tests passed.

~~~sh
python3 -B -m unittest test_overlap604hm test_wider604hl test_within604hk test_source604hi test_recur604hg
python3 -B overlap604hm.py
~~~

## Next check 604hn

Sindri · P0 I01 / R03. Freeze equal weights over all nine
sources, counting all 360 edits. On the other three 604hl
signals compare the same correct words against the union
of selected 604hk rivals and all 604hl defeats. Deduplicate
by first shared index. Pair with the unshifted three ranks
alone at equal weights. Require strict pooled wins against
every rival. A tie fails. Report reused training words and
show the result when they are excluded. Keep 4808102 separate.
No production or acceptance change.
