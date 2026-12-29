# 604p · Timing and carrier together transfer the marker outcome both ways

December 29 · Sindri · P0 I03 / I01 · preliminary. At word 11 entry
exchange the [604o](state604o-results.md) states on the same two
recordings. Both have an exact first pass and the same 17 wrong
payload bits after refinement in every replay. Only the stock arm
receives the intervention. The other arm remains an unchanged control.

| State from opposite recording | A/A input, marker errors | B/A input, marker errors |
|---|---:|---:|
| Self control | 19 | 0 |
| Timing | 0 | 0 |
| Carrier | 0 | 0 |
| Fingers | 19 | 0 |
| Timing and carrier | 0 | 19 |
| Timing and fingers | 0 | 0 |
| Carrier and fingers | 0 | 0 |
| All three | 0 | 19 |

Zero means **wrong delivery at 432**, 19 means **no EOM**.
All 19-error patterns match 604m. No recovery calls. Only the
A/A combination of timing and carrier loses EOM on this grid.
Timing is the tracked sample offset, carrier includes frequency
and complex gain, fingers include all other gains and powers.
Neither timing nor carrier alone reproduces the miss on B/A.
Finger exchange never changes this verdict. Neither residual
audio nor fingers alone explain the contrast. Do not use the
miss as a veto. This is a counterfactual on one synthetic message,
not an estimate of error rate or a proposal to change acceptance.

## Reproduce

Use the private 604o cache and a fresh output folder

```sh
OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/transfer604p.py" "$PWD/wid0-exports" state604o transfer604p
```

[Driver](transfer604p.py) uses bits 1 timing, 2 carrier, 4 fingers
and 0 for self transfer. Require table, identical self soft metrics,
fixed front-end grids, exact state assignments, identical unchanged
arm and input digest within recording. Generated code includes local
state only in scratch. Keep the directory outside Git.

## Next diagnostic 604q

Test whether the same dependence extends to payload corruption.
Use the original three-region 604l masks 6 and 7, with identical
word 9 and later additive draws. Both markers were present. Mask 6
was exact, mask 7 had 17 wrong bits. At entry to word 9 exchange
all state, timing and carrier together, and fingers separately
in both directions. Include self transfers. Require exact donor
payload and EOM in both directions before calling a group sufficient.
Check initial and refined bits, unchanged control arm and grids.
If neither group accounts for a full transfer, isolate local audio
on a common state before proposing a fix.
