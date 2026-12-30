# 604fx · A gain bound can retain truth but cannot identify it

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary feasibility

[Plan](terms604fw-results.md#next-check-604fx) · [Bounds](bounds604fx.py)
· [Tests](test_bounds604fx.py) · [Counting clarification](union604fv-results.md#december-30-clarification)

**On the six fixed lists the feasible interval is 0 < s <
0.8215654072, with the upper limit rounded.** This keeps truth
undominated and preserves all three exact singletons. It cannot
make the correct word a unique survivor on 4808152 or 4909562.
Both have alternatives supported by more training labels. The
interval uses known outcomes and does not establish safety or
a usable receiver setting.

## Calculation

Scale the estimated complex gain by s while retaining the same
observations and counts. If F is the fit term and P the squared
gain penalty, the score becomes sF − s²P. For s positive, compare
truth with each relevant rival using ΔF − sΔP, truth minus rival.
For ordinary inclusion, demand a strictly positive difference when
a rival has more votes, and a nonnegative difference when counts
tie. For sole survival, truth must dominate every rival. Tied
counts then require a positive difference and lower rival counts
allow a tie in score.

| Seed | Required | Constraints | Positive s through 1 | At zero |
|---|---|---:|---|---|
| 4800329 | Retain | 0 | All | Retained |
| 4909562 | Retain | 1 | All | Excluded |
| 4808152 | Retain | 110 | Below the open limit | Excluded |
| 4802150 | Unique | 0 | All | Unique |
| 4902794 | Unique | 112 | All | Unique |
| 4905700 | Unique | 0 | All | Unique |

Only the 17-bit rival limits the intersection. Its 35 occurrences
beat 2. Its score ties truth at 274.033497692817 / 333.550433448191,
so equality excludes the truth. At zero all scores tie. The code
uses rational arithmetic over the recorded floating point terms,
then recomputes the complete sets at the midpoint, endpoints away
from ties and 1e−6 to either side of the boundary within the domain.

## Reproduce

Use the [604fu environment](front604fu-results.md#reproduction)
and optional arguments. The analysis reused stored observations.

~~~sh
python3 -B -m unittest test_bounds604fx test_terms604fw test_union604fv test_front604fu
python3 -B bounds604fx.py
~~~

All 12 tests passed. The [604fv check](union604fv.py) also
confirmed the dominant rival, its counts, the distinct training
label count and the margin. No delivery comparison or ARM candidate.

## Next check 604fy

Sindri · P0 I01 / R03. On 4808152 and 4902794 capture both native
and unrotated arrays from the same symbol reads. Assert common
mask and original training labels, unit phase relation and all
earlier counts. Compare native and flat lists in their own frames
and the same union under each score. Test s=1 and the fixed
half-scale diagnostic s=0.5. Do not search for another value.
Keep the 4808152 contrast separate from eight new controls,
the first two per stock class and draw order under 604fp criteria
ranked by SHA-256 of 604fy-<seed> after excluding documented
seeds. Require correct-word inclusion on every new union,
no wrong singleton and no loss of any unique exact baseline.
Report missing words separately from dominated ones. Reject
any failure. Do not change decoder output.
