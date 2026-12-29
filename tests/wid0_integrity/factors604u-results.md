# 604u · Carrier state switches correctness in both directions

December 29 · Sindri · P0 I03 / I01 · preliminary. Follow the
[604t test](robust604t-results.md#next-diagnostic-604u) on case 4804433
at +8 dB with native acquisition coordinates. Bring the selected
word 9 entry variables from the opposite recording. Carrier combines
residual angular frequency and complex gain. Each column counts wrong
payload bits after refinement.

| Replaced | Mask 6 | Mask 7 | Source |
|---|---:|---:|---|
| None | 0 | 17 | 604q |
| Timing | 0 | 0 | new |
| Carrier | 21 | 0 | new |
| Both | 24 | 0 | 604q |
| Fingers | 0 | 19 | 604q |
| Timing and fingers | 0 | 0 | new |
| Carrier and fingers | 23 | 0 | new |
| All | 23 | 0 | 604q |

Every first pass exact. Every marker at 432. No recovery calls.
All errors lie in word 9. With or without finger exchange, carrier
alone transfers correctness but never reproduces the exact 17 errors
in reverse. Timing alone repairs mask 7 but does not damage 6. Thus
one-way repair would overstate timing's role. This does not identify
a safe state estimate on an unseen signal.

From [604q scratch](word604q-results.md) run
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/factors604u.py" "$PWD/wid0-exports" word604q factors604u`.
[Driver](factors604u.py) checks grid, assigned state, input and
second arm. Require exact table. File suffix bits 1, 2 and 4 denote
timing, carrier and fingers respectively.

## Next diagnostic 604v

At native timing and fingers exchange only residual angular frequency,
then only complex gain. Require reciprocal correctness transfer with
both markers, unchanged first pass, grid and control arm. Compare
wrong positions separately to carrier alone and to the original 17.
Use the saved bank with no extra full or self trials.
