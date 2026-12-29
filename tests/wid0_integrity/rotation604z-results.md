# 604z · Rotation during rescoring transfers correctness in both directions

December 29 · Sindri · P0 I03 / I01 · preliminary [604y test](choices604y-results.md#next-diagnostic-604z).
On the two 4804433 recordings change only the phase applied to the
correlations entering coherent rescoring of word 9. Starting from
zero, accumulate 32 times the residual frequency at entry to each
symbol 1 through 39, wrapping after each addition. Both reconstructed
donor histories match the receiver's actual phase values bit for bit.

| Audio | Rotation source | Wrong bits | Refined signs changed vs self | EOM |
|---|---|---:|---:|---:|
| 6 | 6 | 0 | 0 | 432 |
| 6 | 7 | 19 | 19 | 432 |
| 7 | 7 | 17 | 0 | 432 |
| 7 | 6 | 0 | 17 | 432 |

The two wrong outputs differ at 16 positions. Correctness transfers
without transferring the exact error set. First-pass payloads and
markers remain exact, first soft values, sampled grids, entry states
and logged loop trajectories unchanged. Both self controls match and
the second arm is unchanged. Rotation alone is sufficient on this pair.
No decoder has access to the paired trace in operation.

From [604x scratch](persist604x-results.md) run
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/rotation604z.py" "$PWD/wid0-exports" word604q persist604x rotation604z`.
[Probe](rotation604z.py) checks exact phase equality. Compare symmetric
difference of bad arrays on 6-7 and 7-7. Unwrap column zero of phases
on each self run. End phases are +6.194305 and −20.147734 radians
respectively. Peak departures from the line joining endpoints are
0.811334 and 0.353234 radians. Require table and tolerance 0.000001.

## Next diagnostic 604aa

Split each unwrapped trajectory into the line from zero to its last
sample and the residual. Exchange just the line, then just the
residual. Require reciprocal transfer for the line and native verdicts
for residual exchange, unchanged first pass, tracking and markers.
Include zero rotation on both as an ablation. No fitted threshold.
