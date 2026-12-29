# 1039 · Some rolling decisions reverse after twice the usual delay

December 29 · Sindri · P0 I22-P · preliminary Playback.
[1038 design](free1038-results.md#next-diagnostic-1039). Follow the
best survivor after each pair of coded metrics. For payload bit i,
emission is at step i + 34. If any best path disagrees with terminal
at or after emission, record one plus the last disagreeing step minus
i. The maximum measures observed settling delay on this finite trace.
The second group agrees at emission and at the end but differs in
between. A zero maximum means no observed disagreement in that group.

| 9680101 half columns | Differ at emission | Max delay | Beyond 68 | Reverse then return | Max delay | Beyond 68 |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 7 | 42 | 0 | 18 | 66 | 0 |
| 3 | 23 | 80 | 6 | 20 | 84 | 6 |
| Except 3 | 6 | 50 | 0 | 8 | 52 | 0 |
| All | 0 | 0 | 0 | 0 | 0 | 0 |

All four 9680102 rows are zero. Rolling and terminal paths match the
existing observer bit for bit. Reject the proposed 68-step bound.
Exceeding it measures late disagreement, not necessarily disagreement
at exactly 68. The [terminal paths](free1038-results.md) themselves
include wrong payloads. Do not turn this into a longer delay default
or treat path stability as integrity evidence.

After 1033 run
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/settle1039.py "$D/obs1033"`.
Require exact table. From tests/sindri/90 run
`python3 -B -m unittest test_settle1039 test_cross1028`.
[Trace](settle1039.py) and [controls](test_settle1039.py) cover late
reversals, ties, boundary truncation and single-site deletions. The
synthetic parity case uses a settled suffix because the existing
observer requires agreement at the payload boundary and end of trace.

## Next diagnostic 1040

Test the same 34 and 68 step measures on the saved full stock and
half projections for 9680101, 9680102 and both intact and noisy 1003
pairs. Separate stable wrong bits, changed wrong bits and late
reversals in exact controls. Reject any implication from stability to
correctness on one stable wrong bit. Require parity with saved stock
payloads and evaluate whole payloads separately. No new panel.
