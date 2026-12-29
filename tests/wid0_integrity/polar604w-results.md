# 604w · Phase reproduces the gain exchange on both recordings

December 29 · Sindri · P0 I03 / I01 · preliminary.
[604v plan](carrier604v-results.md#next-diagnostic-604w). At entry
to word 9, set complex gain to one source's magnitude times the
other source's unit phasor. Keep residual frequency, timing and
fingers native on each +8 dB recording of 4804433.

| Audio | Swap | Refined wrong bits | Marker | Compared to | Differing buffered bits |
|---|---|---:|---|---|---:|
| 6 | Phase | 0 | 432 | Full gain swap | 0 |
| 6 | Magnitude | 0 | 432 | Native | 0 |
| 7 | Phase | 36 | Missing | Full gain swap | 0 |
| 7 | Magnitude | 17 | 432 | Native | 0 |

The phase exchange matches the full gain exchange in both directions.
Magnitude alone retains the original verdicts and all error positions.
Every first pass exact through marker 432. Earlier tracking, input,
zero-offset grid and second arm unchanged. No recovery calls.
On 7, phase exchange loses the marker and still leaves corrupted
bits. This supports a phase effect conditional on residual frequency
on one pair. There is no operational phase source or proposed veto.

After [604v](carrier604v-results.md) in the same scratch directory run
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/polar604w.py" "$PWD/wid0-exports" word604q carrier604v polar604w`.
[Driver](polar604w.py) checks entry state and reports the symmetric
difference of error sets. Require exact table.

## Next diagnostic 604x

Determine whether the carrier effect survives a word of native tracking.
Use the prior 604q states at entry to word 8. Exchange residual frequency
and complex gain jointly there only, checking both directions with
unchanged prehistory, saved self anchors, second arm and grid.
Measure phase and frequency at entry to word 9 and buffered errors by
word. Require the 604u reciprocal correctness result, no earlier errors,
unchanged first pass and marker 432 to support persistence. Otherwise
locate the first divergent tracking update inside word 9. Keep the
17-position reproduction criterion separate.
