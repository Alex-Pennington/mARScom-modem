# 604gr · Removing shifted agreements erases every correct control agreement

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](agreement604gq-results.md#next-check-604gr) · [Analysis](subtract604gr.py)
· [Tests](test_subtract604gr.py)

**Reject subtraction.** A word shared by both frames under a
shifted mask can be the correct answer. Removing such words
eliminates 175 of 175 correct agreements on the nine comparison
inputs, including all 144 on the four stock-exact inputs.
This tests an offline selector. No accepted message changed.

## Identity and paired controls

For each triple remove a shared word if it appears in the
corresponding shifted agreement list at any training index.
Preserve the full count of every other word. Rank by agreement
count and edited gain score as in [604gq](agreement604gq-results.md).
Intersect the native and flat undominated sets for that mask.

On 4801966 the full list of 1,536 training choices per mask retains
all 12 correct agreements. Wrong agreements drop from 7,994 to
2,888. Each of the nine intersections still contains two or
three words. Only (16, 19, 22) retains truth, accompanied by
two wrong words both before and after subtraction.

For each separate input, use the same four training indices
as [604gp](transfer604gp-results.md). Of 324 pairs, 268 agree
before subtraction. Of the 93 wrong agreements, 49 remain.
The short lists test preservation. Their ambiguity counts
cannot be compared as rates with the full diagnostic list.

| Intersections across masks | Exact alone | Wrong alone | Multiple | Empty |
|---|---:|---:|---:|---:|
| 4801966 before | 0 | 0 | 9 | 0 |
| 4801966 after | 0 | 0 | 9 | 0 |
| Nine controls before | 52 | 18 | 9 | 2 |
| Nine controls after | 0 | 26 | 0 | 55 |

For 4902794 all seven exact singletons and the two ambiguous
sets containing truth become wrong singletons. On the four
stock-exact cases each of 36 intersections changes from truth
alone to empty. No receiver fallback or delivery is implied.
Masks share a fitting case and each pair reuses observations.

## Reproduction

Use [604fy setup](frames604fy-results.md#reproduction) and g++.
Run from this directory. This check reused 604gq words for
4801966 and stored input observations for the controls.
The script reconstructs both. Require exact counts.
All 24 targeted checks passed.

~~~sh
python3 -B -m unittest test_subtract604gr test_agreement604gq test_transfer604gp test_masks604go test_attain604gn test_extent604gm test_third604gl test_force604gk
python3 -B subtract604gr.py
~~~

## Next check 604gs

Sindri · P0 I01 / R03. Restore the unsubtracted intersections.
Score only the remaining fingers outside the union of original,
selected and shifted masks with the same fold exclusion. Require
a unique common score winner across frames. Test whether this
separates the three words at (16, 19, 22) on 4801966, preserves
the correct singletons and avoids every sole wrong decision
on the sampled controls. Keep ambiguity or missing truth visible.
No assumption of independence between neighboring offsets.
