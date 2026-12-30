# 604gq · Paired agreement still favors wrong words

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](transfer604gp-results.md#next-check-604gq) · [Analysis](agreement604gq.py)
· [C++ replay](closed604gq.cpp) · [Tests](test_agreement604gq.py)

**Reject agreement plus count and gain as a sufficient selector.**
On 4801966, only 12 of 8,006 matched agreements were correct
under the nine selected masks. They use eight distinct training
proposals. All nine masks retain wrong answers after ranking.
The shifted control even yields a single surviving wrong answer
at (16, 22, 34). These are hypothetical choices on one known
wrong word. No message was delivered or changed.

## Same first-pass training, two views

Recalculate second-pass soft bits from the stored observations.
The [receiver solver](../../third_party/m110-modem/src/m110d/appd_walsh.h)
matched all 3,072 unmodified words and the [604gp](transfer604gp-results.md)
exact counts under each mask. For each training proposal count an
agreement only if the two views give the same entire 40-bit word.
Deduplicate by output identity across all masks for the last column.

| Arm | Pairs | Exact in both | Same wrong | Disagree | Distinct shared words |
|---|---:|---:|---:|---:|---:|
| Original | 1,536 | 0 | 1,132 | 404 | 28 |
| Nine selected | 13,824 | 12 | 7,994 | 5,818 | 282 |
| Nine shifted | 13,824 | 0 | 8,973 | 4,851 | 189 |

Advance every extra finger one position in the ordered list
−7 through −1 then +1 through +7, wrapping at +7. Keep the
sites, centers and counts. Moving from shifted to selected
yields 12 paired exact gains and no exact losses, with 13,812
neither exact in both. Native and flat exact totals change
from 0 and 0 to 13 and 24. The selection was fitted with truth.
This control tests sensitivity to offsets. It cannot establish
a gain on independent inputs or estimate a delivery rate.

## Scoring the agreements

Within each mask retain words undominated on agreement count
and [gain score](held604ft.py), with the current fold excluded
from its gain fit. Compute that score four ways, crossing the
two frames with the original and edited selections. The table
shows the edited selections. Both original scores excluded
truth for all nine. Ranks count one plus the number strictly ahead.

| Sites | Exact / agreements | Count rank | Gain rank native / flat | Survivors native / flat |
|---|---:|---:|---:|---:|
| 15, 16, 22 | 0 / 840 | — | — | 3 / 3 |
| 16, 17, 19 | 4 / 982 | 30 | 8 / 9 | 5 / 4 |
| 16, 17, 22 | 1 / 835 | 62 | 2 / 2 | 4 / 5 |
| 16, 19, 22 | 5 / 846 | 30 | 3 / 5 | 3 / 4 |
| 16, 19, 26 | 1 / 1,017 | 39 | 2 / 3 | 3 / 3 |
| 16, 22, 26 | 0 / 886 | — | — | 6 / 5 |
| 16, 22, 27 | 0 / 854 | — | — | 6 / 4 |
| 16, 22, 30 | 0 / 852 | — | — | 4 / 4 |
| 16, 22, 34 | 1 / 894 | 65 | 7 / 7 | 5 / 5 |

Only (16, 19, 22) retains truth in either frame, along with
wrong rivals in both. On the last shifted control 962 agreements
give 107 distinct wrong words, reduced to a singleton under
each of the four scorings. The frames, fits, training labels
and arms all reuse observations. Excluding a fold in the gain
fit does not remove this dependence.

## Reproduction

Follow [604fy setup](frames604fy-results.md#reproduction).
The diagnostic requires g++ with C++17 and uses the unmodified
header. This run used saved observations. Require exact counts
and ranks. All 22 targeted checks passed.

~~~sh
python3 -B -m unittest test_agreement604gq test_transfer604gp test_masks604go test_attain604gn test_extent604gm test_third604gl test_force604gk
python3 -B agreement604gq.py
~~~

## Next check 604gr

Sindri · P0 I01 / R03. On saved words remove any selected
agreement also found at any training index of the corresponding
shifted mask. Test whether the remaining count and edited gain
frontiers intersect in truth alone. Check the same subtraction
on the nine separate 604gp controls at the same four training
indices. Reject on a lost correct agreement, a sole wrong
survivor or no unique recovery on the diagnostic. This is a
test of whether the shifted arm can act as a negative control.
