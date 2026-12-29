# 993 · Three wrong paths exclude every fixed linear repeat weighting twice

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/863aef865f8442ba61bf56edecd9707183b09be4/SINDRI_STATUS.md)

**Preliminary offline diagnosis.** Even with separately chosen weights
for each recording, a nonzero nonnegative linear combination of
the four repetitions cannot make truth optimal at zero or positive
delay on 9680101. This strengthens the [single deletion](drop992-results.md)
test and differs from a conflict across timings such as [823](slots823-results.md).

The driver independently re-encodes three complete rivals differing
only inside information bits 630–712. For each rival its excess cost
is the dot product of the four entries below with the copy weights.

| Delay | Rival 1 | Rival 2 | Rival 3 | 3 × first + second + third |
|---|---|---|---|---|
| zero | −334,454,−752,−540 | −586,−272,1132,1458 | 1004,−1214,130,−154 | −584,−124,−994,−316 |
| positive | −322,456,−738,−458 | −592,−268,1154,1460 | 1010,−1206,140,−148 | −548,−106,−920,−62 |

Both sums are strictly negative in every coordinate. At least
one wrong path wins for every allowed weighting, even using only
these three alternatives. All three rejoin inside block 7, so
adjusting other blocks cannot change this ordering.

Negative delay admits weights (251,425,65,259), minimum rival gap
27474. Equal unit weights give the three 9680102 exact controls
positive gaps 314, 332 and 246. Magnitudes depend on scale.
These are oracle bounds for unrestricted 1920-bit terminal scoring.
They do not establish rolling output, EOM acceptance, population
rates or limits on nonlinear or within-block weighting.

## Reproduction

Use [990 traces](repeat990-results.md#reproduction) and SciPy
(tested 1.17.0).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/cone993.py "$HELD" "$REPEATS"
```

[Driver](cone993.py) uses linear programming only to propose
directions and multipliers. Require exact integer checks, including
agreement with an independent 8-best trellis. Alternate valid
certificates may result with other solvers. Next test whether one
split at the middle of block 7 removes the obstruction.
