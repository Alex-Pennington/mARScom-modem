# 604gw · No common subset of the 20 additions preserves the paired controls

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](fingers604gv-results.md#next-check-604gw) · [Analysis](joint604gw.py)
· [Tests](test_joint604gw.py)

**Reject this fixed family.** Among 1,048,576 subsets of the
20 additions, at least one retains the gain on 4801458 and
all three direct loss controls. None also preserves the 26
other exact pairs lost to disagreement on 4900523. Only
checking wrong agreements would have missed this failure.
The result applies to the same selection across proposals
with training, timing and observations fixed. The original
payload integrity problem remains open.

## Required agreements

Use [604gt](disjoint604gt-results.md) proposal indices. Start
with 4801458 indices 877 (original exact) and 1182 (new gain).
Add 4900523 indices 848 and 1145 (original exact to same wrong)
and finally the 26 on that input that went from exact agreement
to a split. Require the entire word correct in both views.
The second signal's 226 gains are unconstrained here. Adding
requirements cannot revive an excluded subset.

| Accumulated requirements | New strict exclusions | Rows still possible | Verified example |
|---|---:|---:|---|
| Both 4801458 proposals | 1,023,724 | ≤24,852 | Yes |
| Also both direct losses on 4900523 | 0 | ≤24,852 | Yes |
| Also the 26 splits on 4900523 | 24,852 | 0 | No |

The same example works on the first two stages. Its zero-based
subset indices are 70, 21 and 69 in the [frozen offset order](transfer604gp.py)
at 16, 19 and 22, with the first offset at bit zero. Both
the Python and unmodified C++ closed-path solvers recover truth
on the eight required views. Each stays exact in Python after
a 1e−5 adverse shift per signed bit. This establishes existence
only. The remaining rows in those stages are upper bounds.

## Why all final exclusions hold

Enumerate 128 × 64 × 128 local choices. For a given training
proposal and frame the fit is fixed. Recalculate both soft bits
at each site for every local choice. The margin of truth over
a fixed legal word equals its original margin plus three local
changes. A negative value below −1e−8 against even one legal
word is enough to rule out a combination. Verify each new rival
independently in [cyclic encoder order](third604gl.py). Retain
near ties for full-path checking. No tie blocked a decision.

Four native rivals on 4801458 first exclude 737,152, 269,568,
6,867 and 10,137 combinations in order. The last seven checks
partition the remaining 24,852 as follows. These numbers depend
on probe order and count only newly excluded choices.

| Seed | Training index | View | Removed |
|---|---:|---|---:|
| 4900523 | 61 | Native | 14,136 |
| 4801458 | 877 | Flat | 7,752 |
| 4801458 | 1182 | Flat | 2,660 |
| 4900523 | 518 | Native | 228 |
| 4801458 | 1182 | Flat | 18 |
| 4900523 | 1145 | Native | 39 |
| 4900523 | 668 | Native | 19 |

The original outcome determined which pairs were examined.
The million alternatives are arithmetic on stored observations,
not independent trials. No production change, delivery estimate
or validation submission follows.

## Reproduction

Use [604gt setup](disjoint604gt-results.md#reproduction).
This diagnostic reused its stored observations. Require exact
counts and strict score signs. The synthetic test compares
160 predicted margins to complete recalculation on two frames,
including the exact mask at every edited site. All 454 tests
in the integrity directory passed.

~~~sh
python3 -B -m unittest test_joint604gw test_fingers604gv test_sites604gu test_disjoint604gt test_margin604go
python3 -B joint604gw.py
~~~

## Next check 604gx

Sindri · P0 I01 / R03. Keep the original list intact. On the
four 604gt inputs compare original shared words with the union
of original and selected agreements. Deduplicate training
support per word across masks. Rank both lists using original
fold-excluded gain in each view. Trace the three direct wrong
transitions by full identity. Require truth in both frontiers,
no new surviving wrong, no wrong singleton and preservation of
every exact singleton. Use the shifted union as the paired
control. If truth already loses to an original rival, identify
whether count or score prevents recovery. No delivery changes.
