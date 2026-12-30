# 604bm · Five blocks exclude every complementary full-rank split

December 30 · Sindri · P0 I04 / I01 · Preliminary [subset bound](visible604bl-results.md#next-check-604bm).
For two original targets and three separate low controls, even
the subset most favorable to truth leaves a strictly superior
one-symbol change. The half containing that position cannot have
truth as its optimum over the complete word code if it has rank 40.

| Seed / block | Positions with a strict witness | Largest lower bound in score units |
|---|---|---:|
| 4803830 / 9 | 6, 25 | 1.336959 |
| 4802302 / 4 | None | −2.188575 |
| 4905275 / 1 | 12 | 2.101351 |
| 4803156 / 1 | None | −4.413853 |
| 4904881 / 0 | None | −0.782043 |
| 4906350 / 9 | None | −23.015696 |
| 29126412 / 3 at −3 dB | 2 | 0.514832 |
| 29126415 / 0 at −3 dB | None | −1.893787 |
| 29126415 / 4 at −3 dB | None | −1.085876 |
| 29126416 / 2 at −3 dB | 32 | 1.080623 |
| 29126417 / 0 at −3 dB | 23, 34 | 1.272540 |

No +8 dB witness. The largest bound there is −0.408263 on
29126415/0. These are selected examples, with both 29126415
blocks from the same source.

The [calculation](bound604bm.py) holds the discovery fit fixed.
For each of 120 changes, only its energy and pair products with
that position change. Keep the position and choose the 19 smallest
signed contributions among all other positions, counting zeros
outside the eight-symbol neighborhood. This minimizes the change
over every size-20 subset containing that position. Check every
minimum by direct score subtraction within 1e−8. No sign is
within 1e−8 of zero. The bound depends on the changed digit.
A negative bound does not supply a single working partition.
The result does not apply to rank-deficient halves, shorter
candidate lists, joint scoring or other receiver metrics.

After [604bj setup](split604bj-results.md) with external scratch D,
require exact indices and bounds within 0.00001.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/wid0_integrity/bound604bm.py "$D"
(cd tests/wid0_integrity && python3 -B -m unittest test_bound604bm)
~~~

## Next check 604bn

Sindri, I04. Search balanced complementary masks jointly. Each
position must satisfy all three single-symbol inequalities on its
assigned side. Use the eight-symbol radius to keep a bounded state.
Validate against exhaustive small examples and direct scores. If
no split exists even before checking rank, reject full-rank halves
for that block. Report any feasible masks as necessary conditions only.
