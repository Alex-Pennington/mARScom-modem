# 604h · Finger selection alone leaves most damaged words unresolved

December 29 · Sindri · P0 I03 / I01 · preliminary offline attribution.
[Plan](coverage604g-results.md#next-check-604h) · [observer](masks604h.py).
No full receiver candidate. All eight normalized export pairs matched.
Both native soft streams reconstructed to 1e−10 absolute plus relative
tolerance. Both word decisions matched exactly. No timing or phase
trajectory changed. All nine matched complete control words remained
exact under every comparison. Control 4905287 lacks a full word 7.

The first pass tests finger power after the current symbol updates it.
Refinement uses the saved mask from before the update. Both use the
same threshold computed before that update. The table gives errors
for word indices starting at zero. Mask changes count differing
symbol-finger pairs out of 600. Pre/pre reruns first-pass energy with
the earlier mask and uses those decisions to train the refinement.
Post/post instead changes only the refinement mask. Neighbor tests
include one extra finger throughout, using native first-pass training.

| Seed / word | Mask changes | Native first / refined | Pre first / pre refinement | Post/post | −1 / +1 chip | Refined training | Truth training |
|---|---:|---|---|---:|---|---:|---:|
| 4804433 / 1 | 6 | 17 / 16 | 17 / 16 | 25 | 0 / 11 | 14 | 11 |
| 4800410 / 1 | 1 | 13 / 24 | 13 / 24 | 24 | 19 / 27 | 18 | 16 |
| 4809969 / 7 | 6 | 25 / 22 | 24 / 22 | 20 | 20 / 22 | 22 | 22 |
| 4905104 / 0 | 19 | 18 / 21 | 24 / 10 | 22 | 14 / 18 | 22 | 0 |
| 4905104 / 2 | 0 | 16 / 21 | 16 / 21 | 21 | 21 / 21 | 0 | 0 |
| 4904157 / 4 | 5 | 15 / 18 | 15 / 18 | 18 | 13 / 21 | 0 | 0 |
| 4903969 / 0 | 29 | 12 / 22 | 17 / 10 | 19 | 22 / 19 | 0 | 10 |

Neither mask alignment repaired a damaged word. A left neighbor
repaired one. Training once more on the refined decision repaired
three words but left 4905104 word 0 wrong. These are selected words
only. Transmitted digits were used after reception solely to test
whether truth is a fixed point of the refinement. Four of seven
failed that test. Even the exact result on 4903969 would be lost
on one further iteration. Reject iterating to stability as a general
repair. No promotion, EOM change or fresh gain.

## Reproduce

After [604g](coverage604g-results.md#reproduce) in its private working
directory use

```sh
OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/masks604h.py" "$PWD/wid0-exports" coverage604g
```

Append `cached` to reuse the new observations. Require the table above.

## Next check 604i

Use the captured full words only. Starting at refinement, check for
cycles and transients over at most eight updates. Does one additional
update preserve every initially correct complete payload word on the
eight traces, leave all wrong bytes unchanged or fix the entire payload,
and preserve all marker positions? Any violation rejects that rule.
Compare exact convergence with incorrect stable words before interpreting
a fixed point. No receiver change or new wave panel.
