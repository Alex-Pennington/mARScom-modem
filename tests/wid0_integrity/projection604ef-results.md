# 604ef · A common phase choice separates both references

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**A fixed coherent projection can reverse the two-tap ranking
failure.** On 4803416, mixing the earlier tap with −0.25−0.25i
times the center gives the reference strict leads of 191.225880
on block 2 and 203.874601 on block 6. The latter reference remains
absent from the list. This is a feasibility witness chosen on these
data. It cannot establish a recovery.

[Plan](fingers604ee-results.md#next-check-604ef) ·
[diagnostic](projection604ef.py) · [tests](test_projection604ef.py)

For each selected 40 × 2 complex array Z, with K the row-normalized
neighbor weights, form H = Zᴴ(K + Kᵀ)Z/2. Its diagonal reproduces
[604ee](fingers604ee-results.md) within 1e−9 absolute and 1e−12
relative tolerance. Score a unit vector v proportional to (1, r)
by vᴴHv. The largest minimum eigenvalue of a wrong-minus-reference
difference is negative on both blocks (−841.870257 and −449.123251).
The common strict witness also excludes a positive semidefinite
convex combination of these differences.

| Center coefficient r | Block 2 reference rank | Block 6 reference rank |
|---|---:|---:|
| 0 | 1 | 7 |
| −0.25i | 10 | 1 |
| −0.25−0.25i | 1 | 1 |
| −0.125−0.25i | 1 | 1 |
| −0.125−0.125i | 1 | 1 |
| −0.25−0.5i | 1 | 1 |
| −0.5i | 38 | 1 |
| −0.5−0.5i | 1 | 1 |
| Maximize separately per word | 4 | 687 |

Reject per-word maximization. Its best wrong words lead by
143.340343 and 1299.597231. No ties within 1e−9. The table shows
simple witnesses after exploratory phase and magnitude searches on
block 6. Neither block can now serve as independent evidence.

## Reproduce

Use B from [604ee](fingers604ee-results.md#reproduce). Match
ranks exactly and margins within 1e−6. Four targeted tests passed.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/projection604ef.py" "$B"
(cd "$P" && python3 -B -m unittest test_projection604ef test_fingers604ee)
~~~

## Next check 604eg

Sindri, I01 / R03. Freeze r = −0.25−0.25i for both blocks.
Mix the two active taps before generating proposals, normalized to
unit coefficient norm. Use first and stock-refined labels separately,
width 24, all positions. Add both lists to the 604ed union and rank
by the fixed projection. Require both strict exact leaders without
reference insertion. On failure, separate projection to bit metrics
from digit scores by running the same width directly on four digit
scores per symbol. No change to production. Keep 32126442 untouched.
Require separate controls before considering any candidate.
