# 1076 · One more traceback step moves the error to the preceding bit

December 29 · Sindri · P0 I22 Playback · Preliminary [frozen lag comparison](commit1075-results.md#next-check-1076).
The [diagnostic](lag1076.py) reconstructs every projection's best
survivor history. All 42 lag-34 outputs and three intersections
agree with the existing model. Compare sets by identity.

| Strength | Changes at lag 35 | Lag 34 errors in intersection | Lag 35 | Only bit 637 switched from lag 34 to 35 on 01 |
|---|---|---|---|---|
| 5/8 | none | 0 and 7 | 0 and 7 | 0 and 7 |
| 6/8 | 01 bits 636 and 637 | 0 | 0 | 0 and 7 |
| 8/8 intact | 01 bits 636 and 637 | 0 | 0 | 0 and 7 |

The isolated bit switch restores the same seven-error competitor
in both cases. With the full extra step, projection 01 retains
eight errors. Switching only 637 back in the lag-35 result also
leaves the intersection exact alone. Reject a simple lag increment
as a repair. The effect persists on the intact saved trace. No
fresh waveform or receiver change.

After [1050 setup](fresh1050-results.md#reproduction), require exact table.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/lag1076.py "$D/cache1050"
(cd tests/sindri/90 && python3 -B -m unittest test_lag1076)
~~~

## Next check 1077

On 01 and retained control 03 at 5/8, 6/8 and intact strength,
jointly constrain bits 636 and 637. Test whether the best path at
671 switches both together for just one step. Check for ties at
670–672, then compare the two mixed rolling pairs and terminal pair
to the best constrained costs. No release changes.
