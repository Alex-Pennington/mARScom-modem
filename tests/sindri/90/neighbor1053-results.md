# 1053 · One-bit changes fail to expose the seven-error choice

December 29 · Sindri · P0 I22 Playback · Preliminary.
[Frozen check](omit1052-results.md#next-check-1053) on noisy 10030101.
Reconstructed 1048 index 7 and 1049 index 12 at all three timings.
The anchors differ at zero-based bits 657, 658, 659, 663, 666, 668
and 669. Flip each alone in each anchor and re-render. A win
requires positive cosine change on both intervals for every timing.

| Anchor | Strict wins / 7 | Largest weaker-interval gap at native / +0.25 / −0.25, millionths |
|---|---:|---|
| Seven errors | 0 | −112.8513 / −107.5026 / −117.8666 |
| Exact | 0 | −268.7432 / −267.4168 / −268.7360 |

Reject single-bit improvement as a way to identify this false
preference. Even when supplied all seven error positions, no single
correction wins at any timing. This says nothing about changes at
other positions or independent signals. No application delivery.

Follow [1049 setup](offer1049-results.md) and run the
[driver](neighbor1053.py) from root. Require counts and positions
exactly and gaps within 0.001 millionths.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/neighbor1053.py "$D" "$FRESH" "$MORE" "$D/trace1023"
```

## Next check 1054

Use all 21 pairs of differing bits, same two anchors and timings.
Require at least one strict improvement over the wrong anchor across
all three views and none over exact. If rejected, determine the
smallest joint change within the seven bits using their remaining
subsets, reusing complementary words. No fresh receiver runs.
