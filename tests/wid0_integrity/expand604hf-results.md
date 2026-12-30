# 604hf · A single native proposal defeats the inserted word in both views

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](training604he-results.md#next-check-604hf) · [Analysis](expand604hf.py)
· [Tests](test_expand604hf.py)

**The lead on 4903911 disappears when both lists are included.**
The same 17-bit error beats the correct word by 168.948 native
and 168.861 flat. It occurs once in 1,536 native outputs, at
zero-based training index 15, and never in the flat list. It is
the second word in lexical order among the 122 distinct union
rivals. The full word was matched before counting errors.

## Nested comparisons

Keep the reference for grading in every comparison. Include shared
outputs first, then all outputs in either view. Next include
both views' outputs from [604he](training604he-results.md)
reference training and every one-bit perturbation. Finally add
all 1,536 training words. Count each rival once by word identity.
Keep the original masks and fold-excluded gain score throughout.

| Input | Shared rivals | Union rivals | After replays | With training | Final lead native / flat |
|---|---:|---:|---:|---:|---|
| 4800326 | 26 | 77 | 77 | 1,613 | +849.537 / +772.248 |
| 4808144 | 0 | 0 | 0 | 1,535 | +4514.043 / +4775.143 |
| 4903911 | 42 | 122 | 122 | 1,657 | −168.948 / −168.861 |
| 4903925 | 0 | 0 | 0 | 1,535 | +18551.843 / +18355.685 |

No ties with the reference within 1e−8. All shared leads
match 604he. On 4903911 only one word ever outranks the
reference, beginning with the union. The 11-bit errors from
correct training were already shared proposals. In their
respective views they lose to the correct word by 1064.575
and 1157.404. Thus these path errors and the 17-bit scoring
error require separate explanations. Removing the latter
alone cannot put the missing reference in either output list.

## Reproduction

Use [604hd setup](spectral604hd-results.md#reproduction).
The analysis reused the fixed arrays. Compute reduction in
squared residual energy and verify every shared score against
[604hd](spectral604hd.py) within 1e−8. Require exact counts
and displayed leads within 0.001. All 14 targeted checks passed.

~~~sh
python3 -B -m unittest test_expand604hf test_training604he test_margin604go test_teacher604gd test_spectral604hd
python3 -B expand604hf.py
~~~

## Next check 604hg

Sindri · P0 I01 / R03. Test whether index 15 produces the
17-bit error only at a fragile path boundary. Compare its
best-other-path gap in both views and count exact recurrences
under all 40 single-bit edits of the training word. Pair with
the first shared source of the 22-bit spectral error and the
first shared source of truth on each other signal. Require
zero paired recurrences for both wrong words and at least one
for each correct control. Report single-view recurrences
separately. Keep the evidence conditional on the selected
words. No new inputs, threshold tuning or delivery changes.
