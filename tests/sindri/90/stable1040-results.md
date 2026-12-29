# 1040 · A stable Playback bit can still be wrong

December 29 · Sindri · P0 I22-P · preliminary [1039 test](settle1039-results.md#next-diagnostic-1040).
Track each decision from emission through the final survivor. A stable
bit never changes in that interval. Each wrong bit either stays wrong
unchanged, finishes correct, or moves and returns to wrong. Correct
bits can finish wrong or move and return to correct. Counts below
use the full stock metrics, compared with known synthetic payloads.

| Noisy seed | Delay | Wrong at emission | Stable wrong | Fixed | Back to wrong | Newly wrong | Back to correct | Terminal wrong |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 9680101 | 34 | 29 | 15 | 10 | 4 | 13 | 5 | 32 |
| 10030101 | 34 | 25 | 13 | 10 | 2 | 10 | 6 | 25 |
| 10030102 | 34 | 14 | 7 | 2 | 5 | 14 | 13 | 26 |
| 9680101 | 68 | 32 | 30 | 1 | 1 | 1 | 1 | 32 |
| 10030101 | 68 | 27 | 24 | 3 | 0 | 1 | 0 | 25 |
| 10030102 | 68 | 25 | 22 | 0 | 3 | 1 | 0 | 26 |

Reject bit stability as proof of correctness at either delay. The three
wrong payloads each have some movement at both delays. Stock 9680102
and both intact 1003 controls are exact with no movement. All six half
projections are exact and stable. These selected histories share
conditions and do not establish a rate or a new delivery result.
The 68-step column is a diagnostic with a shorter remaining interval.

After [1034 setup](held1034-results.md) run
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/stable1040.py "$FRESH" "$D/trace1023" "$D/obs1033"`.
[Driver](stable1040.py) checks the saved stock metrics, synthetic truth,
rolling and terminal parity and the error partition. Require exact table.

## Next diagnostic 1041

Use the twelve archived 957 timing traces, disjoint from 1040, plus
only the four nonzero 968 shifts. Check whether a whole wrong payload
can remain stable from delay 34 or 68 onward and whether an exact one
can move. Require archived bit parity at 34 and report by seed, keeping
shifts correlated. No tuning or new waveform runs.
