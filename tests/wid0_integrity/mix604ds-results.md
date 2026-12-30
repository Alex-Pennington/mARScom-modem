# 604ds · Two rivals impose incompatible weights on a single block

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject this entire two-score mixture.** Even allowing a different
weight per block cannot recover 4808480/0 or 4906657/6. In each
case two distinct wrong words impose conflicting requirements.
No single rival scores strictly higher in both dimensions.

[Plan](grid604dr-results.md#next-check-604ds) · [analysis](mix604ds.py)
· [tests](test_mix604ds.py). For each of 1,537 distinct words form
(1−w) × fit + w × union soft score. Scale each column to [0,1]
within the block. To recover the reference require a margin of at
least 1e−10 over every other word. Intersect the 1,536 inequalities
with [0,1]. A lower bound above the upper bound means no solution.
Identify limiting rivals by one-based 604dr fit rank.

| Seed / block | Lower | Upper | Binding ranks lower / upper |
|---|---:|---:|---|
| 4808480 / 0 | 0.479541709 | 0.306006467 | 10 / 31 |
| 4902755 / 4 | 0 | 0.506124978 | — / 21 |
| 4906657 / 6 | 0.957923973 | 0.783972266 | 5 / 553 |
| 4807680 / 1 | 0 | 1 | — / — |
| 4808480 / 1 | 0 | 1 | — / — |
| 4902755 / 3 | 0 | 1 | — / — |
| 4906657 / 8 | 0 | 0.772513092 | — / 347 |

The limiting rivals on 4808480/0 have 21 and 20 bit errors. Their
normalized fit and soft advantages over truth are (+0.021767200,
−0.023624473) and (−0.041888363, +0.094998819). The gap between
bounds is much larger than rounding error. Re-encoding reproduced
all seven original union list orders. These are deterministic
constraints on stored cases, with no delivery experiment.

## Reproduce

Use B from [604dr](grid604dr-results.md#reproduce). Require the
displayed bounds within 1e−8 and exact limiting ranks.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/mix604ds.py" "$B"
(cd "$P" && python3 -B -m unittest test_mix604ds)
~~~

## Next check 604dt

Sindri, I01 / R03. On the same saved candidates, extend the bound
to native fit, fixed incoming-delay fit and eight coherent scores
(original and union masks × first and refined labels × digit and
projected bit scores). Normalize by per-block range. Maximize the
worst truth margin under common nonnegative weights summing to one.
Check each failed block separately, the six required calls and all
seven. Verify a witness or a dual bound independently. A positive
margin above 1e−8 is necessary for this test, never sufficient for
receiver validation. No held-out evaluation with fitted weights.
