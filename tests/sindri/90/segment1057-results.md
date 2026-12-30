# 1057 · Every required bit occurs, but no individual segment helps

December 29 · Sindri · I22 Playback · Preliminary [test](single1056-results.md#next-check-1057).
Compare each stock word with the frozen anchor. Separate changes
after six matching input bits, since the two K=7 encoder states
then coincide. Deduplicate the resulting segments. Reuse single-bit
failures from 1056. Compare all other substitutions on both intervals
at each of the three timings. Grade only after selection.

| Seed | Anchor errors | Unique segments | Multi-bit | Best errors after one substitution | Strict wins |
|---|---:|---:|---:|---:|---:|
| 10030101 | 5 | 14 | 14 | 7 | 0 |
| 10030102 | 0 | 15 | 10 | 1 | 0 |
| 10500101 | 0 | 4 | 4 | 2 | 0 |

Reject single-segment replacement. Every wrong bit on 10030101
has the correct value in at least one alternative. It cannot be
borrowed individually under the tested segmentation without also
changing correct bits. Original 10500102 abstention unchanged.

Use [1055 setup](dispute1055-results.md) and run the [driver](segment1057.py).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/segment1057.py "$D" "$FRESH" "$MORE" "$D/cache1050"
```

## Next check 1058

Compute a lower bound over every path through the union of observed
trellis transitions at each bit, allowing donor changes at equal
states. Compare the stock pool alone, adding the five-error anchor,
and adding the exact 1049 control. Require the exact control reachable
and validate against exhaustive short paths. If the first two cannot
reach zero, identify missing transitions. Offline attribution only.
