# 604fz · Adding the missing word would still leave it behind

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Frozen comparison](frames604fy-results.md#next-check-604fz) ·
[Scoring](missing604fz.py) · [Checks](test_missing604fz.py)

**4801966 has both a coverage failure and a scoring failure.**
Even giving the absent word a score after the fact, 19 to 23
of the 47 distinct rescored words beat it. Between five and
eleven original training words also beat it. Yet changing any
one of its 40 bits lowers the score. A local maximum provides
no evidence of a safe delivery.

## Word index 2 on 4801966

Each entry gives the number strictly ahead of truth and the
margin of truth over the best rival in correlation energy units.
The best rival in each of the first two pools differs by 17 bits.
Matching distances and scores alone do not establish identity.

| Frame | Gain | Rescored union (47) | Training (1,536) | Single-bit changes (40) |
|---|---:|---:|---:|---:|
| Native | 1 | 19 / −579.882 | 5 / −579.882 | 0 / +1,399.803 |
| Native | 0.5 | 20 / −432.443 | 9 / −432.443 | 0 / +931.008 |
| Flat | 1 | 21 / −609.889 | 7 / −609.889 | 0 / +1,352.358 |
| Flat | 0.5 | 23 / −440.930 | 11 / −440.930 | 0 / +904.806 |

## Other cases

At full gain one union rival outranks truth on 4808152 (17 bits)
and one on 4904735 (19 bits) under each frame. At half gain
both margins turn positive. In native and flat order the margins
are +53.629 and +7.094 on 4808152, +47.923 and +58.145 on
4904735. The latter's true word remains ambiguous under the
joint count and score test.

On the other seven inputs no nonempty pool beats or ties truth.
The four stock exact controls have no distinct union competitor.
In all ten cases the reference beats every one-bit neighbour in
both frames and scales. No ties with truth in any pool. These are
the same eight selected controls and two diagnostic signals,
without a fresh confirmation sample.

## Reproduce

Use the [604fy environment and optional export arguments](frames604fy-results.md#reproduction).
This run used the ten already checked observations. The standalone
command reconstructs them before grading. It removes the reference
from each rival set, compares the score separately and never
inserts a word into the receiver. An empty pool has no margin.
Compare the signs and counts exactly, margins within 0.001.

~~~sh
python3 -B -m unittest test_missing604fz test_frames604fy test_bounds604fx test_terms604fw test_union604fv test_front604fu
python3 -B missing604fz.py
~~~

All 18 targeted checks passed. No receiver change or ARM candidate.

## Next check 604ga

Sindri · P0 I01 / R03. Check exact rival identity across the
four frame and gain settings and across training and union
on 4801966. Contrast 4808152 and 4904735. For each frame
derive the full interval of 0 < s ≤ 1 over which truth strictly
wins on score alone against every union rival. Require
a nonempty intersection in each frame across the ten inputs.
Use the fixed 604fx inequality solver and verify endpoint
witnesses from the fit and penalty terms. No gain search or
list change. If impossible, isolate the contributing fingers
and symbol groups on the blocking pair.
