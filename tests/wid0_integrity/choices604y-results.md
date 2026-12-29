# 604y · Changing the symbol choices shifts errors without switching correctness

December 29 · Sindri · P0 I03 / I01 · preliminary [604x test](persist604x-results.md#next-diagnostic-604y).
Use the two native 4804433 histories at +8 dB. At word 9 substitute
the opposite strongest-correlation index dn for carrier and timing
updates, the combined decision dh for finger updates, or both. Insert
after the current quality score. No donor samples or metrics enter.
Later correlations can change through the tracker.

| Feedback | Audio 6 wrong | Audio 7 wrong | Audio 7 distance from native | Audio 7 quality |
|---|---:|---:|---:|---:|
| Self | 0 | 17 | 0 | 0.414461 |
| dn | 0 | 23 | 28 | 0.421702 |
| dh | 0 | 17 | 24 | 0.530181 |
| Both | 0 | 19 | 18 | 0.529706 |

All eight first passes exact, 12 words and both markers at 432.
No recovery calls or second-arm changes. All errors in word 9.
Reject reciprocal transfer. Even an unchanged count can mask a
change of 24 bits. None of the crossed wrong outputs match native.

After [604x](persist604x-results.md) run
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/choices604y.py" "$PWD/wid0-exports" word604q persist604x choices604y`.
[Driver](choices604y.py) checks both self traces, word 9 grids, entry
states and assigned decisions. Require exact counts and quality
within 0.000001. Keep traces outside Git.

## Next diagnostic 604z

Isolate phase compensation in coherent rescoring from tracking.
Reconstruct the cumulative rotation from the saved native residual
frequency history. Swap only that rotation in word 9. Require both
self traces identical, unchanged tracker trajectories and initial
metrics, and reciprocal exact versus wrong transfer with EOM 432.
Check whether the 17 wrong positions match in reverse.
