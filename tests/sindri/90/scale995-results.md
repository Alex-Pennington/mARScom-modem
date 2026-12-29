# 995 · Unequal half weights still exclude truth at two timings

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/73adf6d5def39afd7fea9fd1ca1f5d64f2f5b74d/SINDRI_STATUS.md)

**Preliminary.** Reject relative scale as the sole explanation
for [994](halves994-results.md). Even allowing all eight nonnegative
weights to vary freely with total eight, wrong paths beat truth on
zero and positive delays. Integer sums of rival cost differences
by half, with zero contribution from outside block 7, are

| Delay | Bits 630–674 | Bits 675–719 | Upper bound |
|---|---|---|---:|
| zero | −34,−146,−31120,−242 | −130,−388,−82,−252 | −272 |
| positive | −72,−34,−4018,−4496 | −698,−68,−216,−186 | −272 |

Eight times the largest entry bounds each sum above. A strictly
negative sum requires at least one rival to win. All three
9680102 controls were exact with equal weights.

At negative delay, the following diagnostics use the answers to
select weights (outside 100). Each result shows minimum excess
cost, rolling errors and terminal errors.

| Fit | Weights in order | 9680101 | 9680102 |
|---|---|---|---|
| Target only | 213,307,0,165 / 54,21,0,40 | 2514,15,0 | −44068,22,19 |
| Joint | 184,280,61,154 / 23,44,28,26 | 4766,0,0 | 12256,0,0 |

The joint fit establishes feasibility only. Both answers were
used, leaving no independent validation. Neither fit is a receiver
proposal or evidence of an EOM gain. No defaults changed.

## Reproduction

Use [993 setup](cone993-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/scale995.py "$HELD" "$REPEATS"
```

[Driver](scale995.py) checks integer witnesses and independent
trellis costs. Require two negative bounds and check the listed
weights with grade if solver proposals differ. Next move the split
without changing the rival pool and measure which exclusions survive.
