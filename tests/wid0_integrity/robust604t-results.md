# 604t · Exact incoming tracking still fails with one mixed coordinate pair

December 29 · Sindri · P0 I03 / I01 · preliminary.
[604s design](sustained604s-results.md#next-diagnostic-604t).
Repeat only the crossed coordinates at **mask 6** entry state on the
same 4804433 pair. Both unchanged-coordinate controls from 604q were
exact. All six first passes remain exact at EOM 432. Refined results
below use the same grids as 604s. Earlier state, waveform and second
arm are unchanged within recording.

| Time | Frequency | Audio 6 | Audio 7 | Refined sign changes vs 604s, audio 6 / 7 |
|---|---|---|---|---|
| 7 | 7 | Exact | Exact control | 17 / — |
| 6 | 6 | Exact control | Exact | — / 23 |
| 7 | 6 | Exact | Exact | 13 / 13 |
| 6 | 7 | Missing | Missing | 44 / 44 |

Both missing markers accompany the same 36 buffered errors, 22 in
word 9 and 14 in word 10. Zero first-pass sign changes. The two
matched coordinate pairs tolerate the change in audio. Reject the
stronger hypothesis that mask 6 tracking protects against every
combination. An artificial mix can turn a wrong delivery into a
miss, so separate payload correctness from marker presence.

After 604s run
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/robust604t.py" "$PWD/wid0-exports" word604q sustained604s robust604t`.
[Probe](robust604t.py) uses the saved 604s binary. Require exact table,
compare bad arrays of 6-freq and 7-time elementwise and group by
integer division by 40. Keep scratch files outside Git.

## Next diagnostic 604u

Return to matched native coordinates. Split the [604q](word604q-results.md)
timing plus carrier intervention into timing and carrier separately,
each with and without donor fingers. Use only the eight missing cells.
Require reciprocal transfer of payload correctness with EOM at 432,
unchanged first pass, grid and control arm. Separately test whether
the wrong payload has the original 17 positions. No state selector.
