# 604c · Restoring the marker alone exposes 55 wrong bits

December 29 · Sindri · P0 I01 / I03 · preliminary isolated intervention.
The [604b stop](energy604b-results.md) stands. Its complete rule repaired
the whole message. A diagnostic subset delivered a wrong payload where
stock stopped. This is a single selected stress case, no rate estimate.

On 29120302 the last 40-bit block contains eight payload bits followed
by the 32-bit EOM. [Trace and mask](reason604c.py) uses the same
phase-continuous excursion on word 1, one wave digest and zero-based
indices. The two nonoverlapping interventions reproduce the full
and stock streams by concatenation, including bits after the last byte.

| First decisions retained | Errors in blocks 2, 3, 4 | Final byte errors | Marker errors | Delivery |
|---|---|---:|---:|---|
| None | 14, 18, 23 | 3 | 15 | Missing |
| 2–4 only | 0, 0, 0 | 3 | 15 | Missing |
| 5 only | 14, 18, 23 | 0 | 0 | Wrong, 55 bits |
| 2–5 | 0, 0, 0 | 0 | 0 | Exact |

Blocks 0 and 1 are exact throughout. Last-block retention is sufficient
for the endpoint transition. It provides no check on preceding data.
Reject marker-only recovery. Never infer payload validity from an exact
marker. Next test a shadow comparison limited to blocks strictly before
an already accepted stock endpoint block. Keep the complete stock stop
and endpoint, including any cross-block marker, and test for damage to
exact controls before considering any candidate. No receiver change.

After [604b setup](energy604b-results.md#reproduce), use the existing
scratch build. To build the probe alone without replaying 604b run
`python3 -B -c 'import energy604b as e; e.build()'` once after order523.
Run `OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/reason604c.py"`.
Require the exact table and equality of the outer arms to stock and 604b.
