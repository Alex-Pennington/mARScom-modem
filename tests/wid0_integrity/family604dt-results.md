# 604dt · The wider score family can separate the seven selected words

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**A common weighting exists on the discovery cases.** Its minimum
normalized margin is 0.029712308 across 10,752 competitor comparisons.
This is an in-sample upper limit for this family. It uses truth to
choose the weights and gives no evidence of a new delivery.

[Plan](mix604ds-results.md#next-check-604dt) · [solver](family604dt.py)
· [tests](test_family604dt.py). Use the same 1,537 distinct proposals
per block. Scale each measurement to its observed [0,1] range within
the block. Columns in order are native fit, incoming-delay fit, then
four pairs of coherent digit and projected bit scores. The pairs use
original mask with first then refined labels, followed by union mask
with first then refined labels. Re-encoding checks the incoming word
and all four digit projections. The two 604ds columns match to 1e−12.

| Cases | Rival comparisons | Maximum worst margin |
|---|---:|---:|
| 4808480 / 0 | 1,536 | 0.066539383 |
| 4906657 / 6 | 1,536 | 0.060023732 |
| Six required calls | 9,216 | 0.066539383 |
| All seven | 10,752 | 0.029712308 |

For each rival form the vector of reference minus rival scores.
A convex weight vector gives a lower bound by direct evaluation of
its worst margin. Any convex average of the constraint vectors gives
an upper bound via its largest coordinate. Recompute both from the
unrounded arrays after clipping numerical negatives and normalizing.
All four gaps are below 1e−12. For all seven, columns 2, 5, 6, 8
and 10 carry weights 0.37369577, 0.20141023, 0.08519442, 0.14131655
and 0.19838303. Only 4808480/0 and 4906657/6 support the upper
bound. This is a diagnostic certificate, unsuitable for validation
on independent signals.

## Reproduce

Use B through [604dr](grid604dr-results.md#reproduce), with SciPy
1.17.0. Match margins within 1e−8 and certificate gaps within 1e−9.
Equivalent solutions may differ in weights.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/family604dt.py" "$B"
(cd "$P" && python3 -B -m unittest test_family604dt)
~~~

## Next check 604du

Sindri, I01 / R03. Do not deploy or test the fitted weights on
independent signals. On these same saved sets evaluate two fixed
rules without fitting. Give half the weight to incoming-delay fit
and half equally to the eight coherent scores. As a control give
all ten scores equal weight. Require a unique correct leader with
margin above 1e−8 on every call. If neither passes, determine the
entire feasible weight interval for the incoming fit versus the
mean of the eight coherent scores before further experiments.
