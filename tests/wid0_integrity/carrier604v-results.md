# 604v · A mixed carrier pair loses both markers

December 29 · Sindri · P0 I03 / I01 · preliminary.
[604u plan](factors604u-results.md#next-diagnostic-604v). Change only
the angular frequency wr or complex channel gain h entering word 9 on
4804433 at +8 dB. Use native sampling coordinates, timing and fingers.

| Audio | wr source | h source | Word 9 errors | Word 10 errors | Refined EOM | Hamming distance from joint swap |
|---|---|---|---:|---:|---|---:|
| 6 | 7 | 6 | 18 | 10 | Missing | 27 |
| 6 | 6 | 7 | 0 | 0 | 432 | 21 |
| 7 | 6 | 7 | 0 | 0 | 432 | 0 |
| 7 | 7 | 6 | 18 | 18 | Missing | 36 |

The wr from mask 7 combined with h from 6 loses both markers. The
opposite combination gives two exact payloads. Neither single field
transfers the joint exact versus wrong result reciprocally. Neither
creates the original 17 errors. Distances use the 432 buffered bits
even when no delivery occurred. Initial passes exact with EOM 432.
No recovery calls or control-arm change. This single-case test
mixes states that may never occur together in an actual receiver.

From [604u scratch](factors604u-results.md) run
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/carrier604v.py" "$PWD/wid0-exports" word604q factors604u carrier604v`.
[Driver](carrier604v.py) checks incoming state and grid. Group saved
bad indices by integer division by 40. Require exact table.

## Next diagnostic 604w

Decompose h into phase and magnitude at native wr. On each recording
exchange phase only and magnitude only, keeping timing and fingers
native. Test whether phase alone recreates the complex gain exchange
including exact buffered errors and marker while magnitude alone
preserves native behavior. Require both directions and unchanged
first pass, control arm and grid. These are explanatory interventions.
