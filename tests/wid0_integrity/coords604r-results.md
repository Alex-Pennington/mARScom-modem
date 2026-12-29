# 604r · Word 9 follows sampling coordinates, but the following word breaks at the switch

December 29 · Sindri · P0 I03 / I01 · preliminary. [Frozen experiment](word604q-results.md#next-check-604r)
on 4804433 at +8 dB. Use mask 7 tracking at word 9 entry throughout.
Both reference rows below therefore have a damaged payload. The earlier
mask 6 native exact control had different tracking.

| Mask | Fractional sample | Clock ratio | Frequency Hz |
|---|---:|---:|---:|
| 6 | 0.357400111 | 1.000098485 | −74.886709 |
| 7 | 0.263366984 | 1.000129937 | −74.876028 |

Both acquisitions have origin 6539, phase offset 0 and data start 576
chips. Exchange the sampling parameters in word 9 only. Keep tracking
updates and the original waveform. Compare each row with the same
coordinate donor on its own recording.

| Audio | Coordinates | Word 9 errors | Word 10 errors | Refined EOM |
|---|---|---:|---:|---|
| 6 | 6 | 23 | 0 | 432 |
| 6 | 7 | 17 | 18 | Missing |
| 7 | 7 | 17 | 0 | 432 |
| 7 | 6 | 23 | 20 | Missing |

All first passes exact through EOM. No calls to recovery. In each
crossed row, all word 9 error positions and both sets of soft signs
match the donor despite local differences. The zero-offset grids
agree bitwise from chip 486 of 1280. Peak differences are 0.0182524
and 0.0238780 in table order. The complete buffered prefixes differ
from the respective donors by 18 and 20 bits. Reject a word-only
coordinate exchange for full transfer. Missing rows are not deliveries.

From [604q scratch](word604q-results.md) run
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/coords604r.py" "$PWD/wid0-exports" word604q coords604r`.
[Driver](coords604r.py) verifies prior baselines, explicit self exchanges,
fixed state and unchanged second arm. Require table, exact counts and
coordinate values within 0.000001. Compare saved bad indices below
400 to the matching donor for word 9.

## Next diagnostic 604s

Keep exchanged parameters through words 9–11. Reuse 604r controls
and compare both directions with the donor at common mask 7 state.
Require unchanged word 9 errors, disappearance of all later errors,
EOM at 432 and unchanged first pass and control arm. Split sample
origin and rate together from frequency. Require identical donor
positions in both directions to call either group sufficient.
