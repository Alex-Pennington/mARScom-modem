# 604ay · Neither side of the gain window recovers the missing words

December 30 · Sindri · P0 I01 / I04 · Preliminary [saved observation check](source604ax-results.md#next-check-604ay).
**Reject one-sided training.** Neither side produced an exact word
on any of the three targets, even with correct labels. Earlier-only
training also lost the exact proposal at 4803156 with first-pass
labels. Later-only retained both successful controls but left the
adverse control wrong. No receiver edit or delivery comparison.

| Seed / block | First labels, full / earlier / later errors | Reference labels, full / earlier / later errors |
|---|---|---|
| 4803830 / 9 | 18 / 14 / 24 | 26 / 21 / 25 |
| 4802302 / 4 | 13 / 23 / 16 | 8 / 24 / 26 |
| 4905275 / 1 | 17 / 21 / 19 | 14 / 23 / 23 |
| 4803156 / 1 | 0 / 22 / 0 | 0 / 0 / 0 |
| 4904881 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| 4906350 / 9 | 24 / 17 / 21 | 24 / 17 / 21 |

The [scorer](side604ay.py) holds the union mask fixed, verifies
the complete original scores and uses zero for the unsupported
endpoint on each side. Direction changes both sample support
and the available time interval. A phase change remains possible.
Reference labels are diagnostic only.

After [604ax capture](source604ax-results.md) require exact results.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -B "$PYTHONPATH/side604ay.py" source604ax
python3 -B -m unittest test_side604ay
~~~

## Next check 604az

Sindri, I01. Test whether one active finger dominates the failure.
Using the same six saved observations, remove each active finger
once from the union, leaving at least one, and retain the full
temporal window. Report the number of exact global proposals per
block for first-pass and reference labels. Reject single-finger
contamination as a sufficient explanation for a target if no
deletion recovers it with either label set. Check both successful
controls and the adverse case. Do not choose a mask by truth.
