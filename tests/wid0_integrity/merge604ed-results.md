# 604ed · Missing word also trails 175 wrong candidates

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject adding the three other lists as a fix for 4803416/6.**
None contains the exact word. The closest proposal is eight bits
away. Even scoring the reference separately after selection puts
175 distinct wrong words ahead of it. Block 2 of the same message
keeps its exact leader. Both proposal coverage and scoring remain
open on block 6.

[Plan](transfer604ec-results.md#next-check-604ed) ·
[diagnostic](merge604ed.py) · [test](test_merge604ed.py).
Each entry is minimum Hamming distance / one-based soft rank of
truth, over 1,536 candidates. The two labels refer to training
with the first pass or the stock refinement.

| Block | Original first | Original refined | Union first | Union refined |
|---|---:|---:|---:|---:|
| 2 | 7 / absent | 0 / 350 | 0 / 72 | 0 / 83 |
| 6 | 10 / absent | 8 / absent | 10 / absent | 8 / absent |

After deduplication with stock, block 2 has 4,840 candidates and
block 6 has 4,609. With unchanged [neighbor prediction](neighbor604eb-results.md)
the block 6 leader has 17 errors and exceeds the separately scored
reference by 978.579024 in unnormalized correlation units. The
list and scores shared with 604ec match. The reference is excluded
from proposal generation. The comparison failed before broader
control testing. No receiver changes, delivery claim or ARM candidate.

## Reproduce

Use B from [604ec](transfer604ec-results.md#reproduce). Match counts
and ranks exactly and the score difference within 1e−6.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/merge604ed.py" "$B"
(cd "$P" && python3 -B -m unittest discover -p 'test_*.py')
~~~

All 282 WID 0 tests passed on local x86_64.

## Next check 604ee

Sindri, I01 / R03. On the saved paired 4803416 words, decompose
the prediction into one contribution per active finger and symbol.
Reconstruct the merged scores. Test whether excluding one fixed
finger offset from the scoring sum can put the separately evaluated
reference strictly above every wrong candidate on block 6 while
preserving the block 2 lead. Use the same offset for both blocks,
carry unchanged scores if inactive, and require nonempty support.
Report rank bounds across all offsets. No oracle insertion into the
candidate pool or fitted weights on held-out cases. If all fail,
check whether any wrong word strictly dominates truth on every
active finger before developing new proposals. Preserve the other
69 controls and the held-out 32126442 signal.
