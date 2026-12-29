# 604q · Timing and carrier switch payload correctness but do not transfer the exact wrong bytes

December 29 · Sindri · P0 I03 / I01 · preliminary. Follow the
[604p plan](transfer604p-results.md#next-diagnostic-604q) on 4804433
at +8 dB using **three-region** [604l](window604l-results.md) masks
6 (A/B/B) and 7 (B/B/B). The additive draws are identical from
54911 onward before filtering. Change only the stock arm at word 9.
Every row had an exact initial payload and EOM, 12 blocks, no recovery
calls and refined EOM at 432.

| Source of entry state | Mask 6 refined errors | Mask 7 refined errors |
|---|---:|---:|
| Self | 0 | 17 |
| All from opposite | 23 | 0 |
| Timing and carrier from opposite | 24 | 0 |
| Fingers from opposite | 0 | 19 |

No group met the reciprocal byte criterion. First-pass and refined
soft sign differences between the recordings at fixed mask 6 state
were 0 and 0. At fixed mask 7 state they were 0 and 28. On the latter
state both deliveries are wrong. The residual difference matters.
Audio last differs at 56868, but the zero-offset front-end readings
differ on all 1280 chips, maximum complex distance 1.379314.
Acquisition parameters and local audio remain confounded.

## Reproduce

From [604o scratch](state604o-results.md) run
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/word604q.py" "$PWD/wid0-exports" word604q`.
[Probe](word604q.py) verifies unmodified replay, self parity, control arm,
front-end grid and assigned state. Require the table. For each fixed
donor compare the donor NPZ against the opposite input with family 7
using sign disagreement counts on the two soft columns and maximum
Euclidean row distance on grid. Keep caches outside Git.

## Next check 604r

At common mask 7 tracking state, separate local audio from sampling
coordinates. Record sample origin, phase offset, clock ratio and
frequency for both acquisitions. Exchange those coordinates only
when reading word 9 on both saved recordings. Verify the two self
controls against saved 604q metrics. Compare bitwise matched tails
and full refined error positions. If neither crossed case follows
the other input exactly, reject coordinate-only attribution.
