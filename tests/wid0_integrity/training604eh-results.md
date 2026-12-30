# 604eh · Joint search finds block 6 only with reference training

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject the four unmixed joint lists as a repair.** On 4803416
block 2 remains exact. On block 6 the reference is missing from all
four lists. The expanded pool has 490 rivals ahead of the separately
scored reference, up from 175. Its strongest rival stays unchanged
in score. Adding more proposals alone cannot correct that ordering.

[Plan](mix604eg-results.md#next-check-604eh) ·
[diagnostic](training604eh.py) · [tests](test_training604eh.py)

Each cell gives minimum bit errors / rank of the correct word in a
width-24 joint list (1,536 distinct words). The final column adds
the four lists to [604ed](merge604ed-results.md) and ranks using
unchanged [neighbor prediction](neighbor604eb-results.md).

| Block | Original first | Original refined | Union first | Union refined | Combined |
|---|---:|---:|---:|---:|---:|
| 2 | 9 / absent | 0 / 202 | 0 / 2 | 0 / 141 | 0 / 1 |
| 6 | 9 / absent | 9 / absent | 9 / absent | 9 / absent | 8 / absent |

Block 2 leads by 476.337653 across 8,708 unique words. Block 6
trails by 978.579024 against 8,210 wrong words. The winner has
17 errors. These blocks share one damaged message.

## Diagnostic with known labels

On block 6 alone, replace training labels with the transmitted
digits, keeping observations fixed. The joint search now includes
the correct word at rank 41 on the original mask and 39 on the
union mask. Bit lists still miss by at least six and five bits
respectively. Even with correct training the joint leaders have
18 and 21 errors. This isolates sensitivity to training and search
metric, without proving that either alone suffices. No reference
training enters the saved pool or any receiver.

## Reproduce

Use B from [604ed](merge604ed-results.md#reproduce). Match ranks,
counts and distances exactly, margins within 1e−6. All 291 WID 0 tests passed.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/training604eh.py" "$B"
(cd "$P" && python3 -B -m unittest discover -p 'test_*.py')
~~~

## Next check 604ei

Sindri, P0 I01 / I04 / R03. Compare first-pass and stock-refined
digit labels. Use only agreements to train each leave-one-out
neighbor estimate, renormalize surviving weights and reject empty
support. Generate joint lists under the original and union masks.
Check coverage on both blocks and require a strict exact lead under
each new training score over its own pool plus all 604eh competitors.
Count shared wrong labels. If the rule fails, correct only the
shared errors and separately only the disagreements for diagnosis
using union-mask training, with other positions fixed to the first
pass. Never include these oracle lists in selection. Keep 32126442
and separate controls untouched until a viable rule emerges.
