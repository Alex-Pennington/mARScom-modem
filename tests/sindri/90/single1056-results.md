# 1056 · Neither single flips nor complete disagreement runs escape

December 29 · Sindri · P0 I22 Playback · Preliminary. Reject the
[frozen extension](dispute1055-results.md#next-check-1056).
Score individual disputed bits and then every maximal multi-bit
disagreement run as a joint flip. Keep all three timings and
require both intervals to improve each time.

| Seed | Starting errors | Single moves | Multi-bit runs | Strict improvements |
|---|---:|---:|---:|---:|
| 10030101 after 668–669 | 5 | 63 | 7 | 0 |
| 10030102 | 0 | 48 | 2 | 0 |
| 10500101 | 0 | 15 | 4 | 0 |

All three anchors are stable despite the first being wrong.
The five remaining errors on 10030101 span two disagreement runs
641–664 and 666–677. Flipping these entire runs also changes correct
bits. The 10500102 abstention is untouched. No extra receiver tests.

Follow [1055](dispute1055-results.md) and run the [driver](single1056.py).
Require exact counts and the same frozen 1055 output before scoring.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/single1056.py "$D" "$FRESH" "$MORE" "$D/cache1050"
```

## Next check 1057

Instead of flipping whole runs, copy a single diverging trellis
segment from each of the stock alternatives. End each segment at
six consecutive equal bits (K=7), or the message boundary. Deduplicate
and cap at 64. Require one unique strict improvement at all timings
on the five-error anchor with lower errors, none on both exact
controls. If rejected, determine whether the required bits exist
in the stock alternatives at all.
