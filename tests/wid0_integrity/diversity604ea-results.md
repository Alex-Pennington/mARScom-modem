# 604ea · Distinct inputs still converge on the same wrong word

December 30, 2026 · Sindri · P0 I01 / I04 · preliminary

**Reject identical inputs as the explanation.** On 4802704/3 the
union adds 111 active positions and refinement changes 19 encoded
symbols. Four distinct soft vectors produce four different candidate
lists, yet their leaders all have 18 errors. The native, union first
and union refined leaders are the same wrong word as established in
[604dz](radius604dz-results.md). Union refined puts truth third.

[Plan](radius604dz-results.md#next-check-604ea) · [analysis](diversity604ea.py)
· [test](test_diversity604ea.py). Each cell shows leader errors /
rank of the exact word among 1,536 soft proposals.

| Seed / block | Original first | Original refined | Union first | Union refined |
|---|---:|---:|---:|---:|
| 4802704 / 3 | 18 / 818 | 18 / absent | 18 / 277 | 18 / 3 |
| 4903364 / 0 | 17 / 2 | 23 / 3 | 22 / 3 | 0 / 1 |

On the first case, 49 active positions expand to 160. With reference
labels the original mask misses truth by at least six bits, while
union ranks it first. On the second case 56 expand to 280 with 16
label changes. Reference training puts truth second on the original
mask and first under union. Reference training is diagnostic only.

On 23/26 correct controls the mask changes but no correct control
changes training labels. This cannot validate first-pass disagreement
as a veto. Three [earlier exact refinements](bypass604dw-results.md)
corrected large first-pass errors. No receiver changes or validation
claim.

## Reproduce

Use X and B from [604dz](radius604dz-results.md#reproduce). Require
exact active counts, training differences and ranks.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/diversity604ea.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_diversity604ea test_radius604dz)
~~~

## Next check 604eb

Sindri, I01 / I04. Evaluate all 1,536 union-refined proposals plus
stock on the same 28 saved words. For each candidate predict each
selected digit from its eight nearest symbols on either side using
the triangular weights in 604ao, excluding the digit itself. Rank
by summed real correlation with this prediction across the union
mask. Check direct reconstruction against the coherent matrix.
Require both damaged words first with 26 exact controls unchanged.
If rejected, separate absence from low rank and identify whether
the original wrong stock word is still favored. No substitution.
