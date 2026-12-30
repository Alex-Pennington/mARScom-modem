# 604gv · No common choice among 512 edits preserves both proposals on 4801458

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](sites604gu-results.md#next-check-604gv) · [Analysis](fingers604gv.py)
· [Tests](test_fingers604gv.py)

**The 39 configurations that preserve the original exact pair
on 4801458 and the 32 that recover its new exact pair are
disjoint.** Reject varying just the seven extra offsets at
16 with the two other sites switched as complete groups.
This concerns proposals for the same word and same signal.
It does not measure a delivery change.

## Fixed training and correlated views

At symbol 16 enumerate every subset of offsets −6, −5, −4,
−2, −1, +2 and +5. Cross with the four choices for the
extra fingers at 19 and 22. Keep the original selections.
Check the full 40-bit output from both views against truth,
using the [C++ solver](closed604gq.cpp). The baseline and
full mask outputs matched [604gt](disjoint604gt-results.md).
Each input had 512 distinct configurations.

| Other sites | 4801458 preserve 877 | 4801458 retain gain | 4900523 preserve 848 | 4900523 preserve 1145 | All four |
|---|---:|---:|---:|---:|---:|
| Neither | 17 | 4 | 37 | 78 | 0 |
| 19 | 2 | 12 | 37 | 78 | 0 |
| 22 | 18 | 4 | 37 | 6 | 0 |
| Both | 2 | 12 | 37 | 6 | 0 |

Each row has 128 configurations. The two constraints on
4900523 alone leave 72 possibilities. The two on 4801458
already eliminate every choice. No candidate reached the
conditional check on the 26 remaining losses or the 226 gains
on 4900523. This rules out only the frozen family.

## Reproduction

Use [604gt setup](disjoint604gt-results.md#reproduction).
This run used stored inputs. Require the full table and
zero joint survivors. Nine targeted checks passed.

~~~sh
python3 -B -m unittest test_fingers604gv test_sites604gu test_disjoint604gt test_margin604go
python3 -B fingers604gv.py
~~~

## Next check 604gw

Sindri · P0 I01 / R03. At 4801458 allow every subset of the
20 frozen additions at 16, 19 and 22. Can the same selection
recover the two proposals in both frames? Check all 2²⁰ choices
with strict rival exclusions. Verify survivors with full closed
paths and report any ties separately. If feasible require the
same choice to preserve 848 and 1145 on 4900523. This is a
necessary diagnostic only. Keep all remaining losses as vetoes.
