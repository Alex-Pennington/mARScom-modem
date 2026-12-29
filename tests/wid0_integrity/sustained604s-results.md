# 604s · A continuous coordinate exchange restores the marker with the wrong payload

December 29 · Sindri · P0 I03 / I01 · preliminary offline diagnostic.
[604r design and controls](coords604r-results.md#next-diagnostic-604s).
Use mask 7 tracking at entry to word 9 on both 4804433 recordings.
Keep the chosen coordinates through word 11. Time includes fractional
origin and clock ratio. The other component is acquisition frequency.

| Audio | Time donor | Frequency donor | Wrong bits in word 9 | Later wrong bits | EOM |
|---|---|---|---:|---:|---:|
| 6 | 7 | 7 | 17 | 0 | 432 |
| 6 | 7 | 6 | 19 | 0 | 432 |
| 6 | 6 | 7 | 19 | 0 | 432 |
| 7 | 6 | 6 | 23 | 0 | 432 |
| 7 | 6 | 7 | 19 | 0 | 432 |
| 7 | 7 | 6 | 19 | 0 | 432 |

Both full exchanges transfer the complete donor error set. The word 9
grid, soft values and state through entry to word 10 match the 604r
crosses exactly. The 18 and 20 subsequent errors disappear when the
coordinates stay in effect. The 604r marker losses depend on switching
back. Neither partial exchange transfers donor errors. Matching mixed
coordinates across recordings give identical wrong positions, but the
two mixed combinations differ at 18 positions. Every first pass is
exact with marker 432, no recovery calls, second arm unchanged.

This isolates error identity under already impaired tracking. Restoring
the marker admits an incorrect payload in both full exchanges. These
are privileged counterfactuals on a single case, unsuitable as a fix.

From [604q scratch](word604q-results.md) after 604r run
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/sustained604s.py" "$PWD/wid0-exports" word604q coords604r sustained604s`.
[Driver](sustained604s.py) requires the original acquisition values.
Require exact table. Compare saved bad arrays as sets by coordinate
pair and take the size of their symmetric difference.

## Next diagnostic 604t

Fix the opposite, exact mask 6 incoming state. Reuse the two exact
same-coordinate anchors in 604q. Test all six 604s exchanges on the
same recordings. Require identical grids to 604s, unchanged control
arm, both passes exact through marker 432 in every row. A failure
would refute sufficiency of that state across these coordinate pairs.
