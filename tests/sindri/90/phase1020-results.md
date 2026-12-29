# 1020 · A local phase estimate reverses one Playback comparison

December 29 · Sindri · P0 I22-P · preliminary 150S observation.
Reject SNR scaling as the cause of the negative floating margin.
There is one positive multiplier per burst before clipping. A common
positive scale preserves the sign of any fixed floating comparison.

The [observer](phase1020.py) reuses the [1019 checks](float1019-results.md).
Both noisy replays matched stock stdout and payloads and every repeat
matched after clamping and truncation. The signed real margin on the
18 rival positions × four repeats was −0.1139763 on 10030102 versus
+16.6702021 on 10030101. Negative projections numbered 40 and 23 of
72 across 31 patterns each. Both phase offsets were zero. Multipliers
139.18944 and 139.17211 reproduced raw observations within 5e−7
relative plus 1e−6 absolute. Sites 1416 and 1417 on the target had
three and two opposing repeats respectively.

Estimate an axial BPSK angle as half the argument of the sum of squared
complex symbols in each pattern after descrambling. Subtract this angle.
Either omit all 72 compared observations from estimation or just omit
the current symbol. No labels enter the phase estimate. The first
method depends on a selected comparison. Both are post hoc.

| Projection | Target floating / integer | Control floating / integer |
|---|---:|---:|
| Native | −15.864 / −12 | 2320.027 / 2112 |
| Exclude 72 | 69.759 / 74 | 1564.462 / 1280 |
| Omit self | 127.345 / 130 | 1576.985 / 1300 |

Integer includes per-repeat and sum clipping. Positive favors truth.
Both rotations weaken the control. This single competitor does not
measure decoding or acceptance. Keep the receiver unchanged.

After [1003 setup](fresh1003-results.md#reproduction), run
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/phase1020.py "$D" "$FRESH"`
from root. Require exact integers and margins within 0.001.

## Next check 1021

Apply only the leave-one-out angle at every data position on both
1003 seeds, noisy and intact, without choosing positions by outcome.
Keep native scale, truncate and clamp repeats and saturate sums as
before. Reconstruct stock repeat and summed observations first.
Compare whole-payload rolling and terminal error counts. Reject on
any increase, lost intact control or no improvement in noisy totals.
This is an offline metric check. No EOM or delivery credit.
