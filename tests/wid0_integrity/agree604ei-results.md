# 604ei · Both passes agree on six wrong training symbols in block 6

December 30, 2026 · Sindri · P0 I01 / I04 / R03 · preliminary

**Reject agreement-only training.** In each damaged block at least
one in three agreed labels is wrong.
On 4803416/6 the joint lists still miss truth. On 4803416/2 the
last position (39, zero-based) has no agreed neighbor within eight
symbols. Neither mask can form a score there. Count this as
unsupported, with no fallback and no decoder decision.

[Plan](training604eh-results.md#next-check-604ei) ·
[diagnostic](agree604ei.py) · [tests](test_agree604ei.py)

| Block | Both correct | Same wrong | First alone correct | Refined alone correct | Disagree and both wrong |
|---|---:|---:|---:|---:|---:|
| 2 | 9 | 5 | 7 | 9 | 10 |
| 6 | 12 | 6 | 5 | 8 | 9 |

Remove the current symbol and all disagreements from the triangular
neighbor estimate. Renormalize surviving weights. Use the resulting
four digit scores for joint proposals and ranking over the new list
plus [604eh](training604eh-results.md). On block 6, the original
mask gives 8,790 distinct candidates, a 24-error leader and a
reference deficit of 459.722578. The union gives 8,726 candidates,
a 17-error leader and a deficit of 1239.939610. Neither pool contains
the correct word. Neither label agreement nor its absence validates
a payload.

## Separate label interventions

For diagnosis only, start from the first-pass labels and substitute
known correct digits on one subset at a time. Use the union mask.
On block 2, correcting just five shared errors or just 19 errors
on disagreements puts the reference first. On block 6, correcting
the six shared errors leaves a 15-error leader. Correcting the 17
other errors leaves a 24-error leader. Neither reaches the reference.
Correcting both subsets previously restored list membership on
block 6 but left 38 proposals ahead. This localizes a limitation of
the training score even under perfect labels. No oracle decisions
are available to the receiver. These are two selected words on
one signal, with no independent rate or delivery inference.

## Reproduce

Use B from [604eh](training604eh-results.md#reproduce). Require
exact counts and classifications, margins within 1e−6. All 293 tests passed.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/agree604ei.py" "$B"
(cd "$P" && python3 -B -m unittest discover -p 'test_*.py')
~~~

## Next check 604ej

Sindri, P0 I01 / R03. On the saved 604eh pools, isolate temporal
weighting from label choice. Decompose the 604eb score into eight
absolute lags with the original edge normalization held fixed.
Reconstruct every saved score. Test whether any nonnegative lag
weights summing to eight allow a strict reference lead, separately
and jointly for both blocks. Verify any impossibility result with a
convex combination of wrong-minus-reference differences covering
all eight lags. A fitted witness is diagnostic only. Do not insert
references into lists, tune on 32126442 or change delivery.
