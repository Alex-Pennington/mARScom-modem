# 604em · The exact word and a 20-bit error both confirm themselves

December 30, 2026 · Sindri · P0 I01 / I04 / R03 · preliminary

**Reject self-confirmation as an integrity check.** In 4803416
block 2, both the exact leader and its incorrect runner-up become
strict winners when each supplies its own training labels. Under
the wrong labels, the correct word is present but ranks ninth.
On block 6 neither leading word repeats and neither search reaches
the missing reference. No delivery decision changed.

[Plan](laglist604el-results.md#next-check-604em) ·
[diagnostic](fixed604em.py) · [tests](test_fixed604em.py)

Use the top two words of each saved [604el](laglist604el-results.md)
pool. Train once per word with the same split lag weights. Regenerate
a fresh width-24 joint list per fit. Verify the two tap sums against
the training matrix and the self-score against the saved value.
Lead measures the top two scores within the regenerated list.

| Block | Parent rank | Parent errors | Parent rank after training | Leader errors | Reference rank | Lead |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 1 | 0 | 1 | 0 | 1 | 328.715191 |
| 2 | 2 | 20 | 1 | 20 | 9 | 242.541972 |
| 6 | 1 | 21 | 2 | 23 | absent | 2.808814 |
| 6 | 2 | 21 | 10 | 22 | absent | 29.310029 |

With the block 2 runner-up as teacher, the earlier tap favors it
over truth by 685.533158. The center favors truth by 373.574276.
The sum favors the wrong word by 311.958882. The split suggests
a falsifiable consistency test. It provides no independent vote.
Both block 6 lists still miss truth by at least nine bits.
These four fits share one signal and cannot establish rates.

## Reproduce

Use B from [604el](laglist604el-results.md#reproduce). Require
exact ranks and distances, score differences within 1e−6. All 302 WID 0 tests passed.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/fixed604em.py" "$B"
(cd "$P" && python3 -B -m unittest discover -p 'test_*.py')
~~~

## Next check 604en

Sindri, P0 I01 / I04 / R03. Score every saved pool rival with
the two per-tap matrices trained on the proposed word. Test
whether requiring a strict win on each tap rejects the wrong
block 2 fixed point and the two wrong block 6 leaders without
losing the exact block 2 word or any of the six eligible 604ek
leaders on their own lists. Report the strongest competing margin
per tap. A lost control rejects the rule. No pruning, suppression
or new proposals. Missing block 6 coverage remains separate.
Keep 32126442 sealed.
