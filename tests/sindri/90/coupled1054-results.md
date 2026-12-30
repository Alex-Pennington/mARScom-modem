# 1054 · An adjacent pair exposes the false Playback winner

December 29 · Sindri · I22 Playback · Preliminary [frozen check](neighbor1053-results.md#next-check-1054).
Of 21 pairs, **668 and 669** alone beat the seven-error word on
both waveform intervals at all three timings. The minimum cosine
increase was 0.00003516026146. None of 21 beat the exact control.
This correction still leaves five errors. Its positions were chosen
using the transmitted bits. No integrity or admission claim.

The [driver](coupled1054.py) renders each distinct alternative once.
A two-bit flip from one anchor is a five-bit flip from the other.
Of these complementary five-bit changes, three beat the wrong word
and none beat exact. The best flips 657, 658, 659, 663 and 666.
These correlated comparisons have no independent statistical weight.
The two-bit test passed, so the larger search was unnecessary.

Use [1053 setup](neighbor1053-results.md) from the modem root.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/coupled1054.py "$D" "$FRESH" "$MORE" "$D/trace1023"
```

Require exact counts and positions and minimum gap within 1e-9.

## Next check 1055

Propose adjacent pairs without truth. Use only positions where
the original pooled stock list disagrees. Require both bits disputed
and cap at 64 candidate pairs per signal. Check strict wins against
the original selected word at all timings. Require a unique improving
pair on 10030101 and no change on exact 10030102 or 10500101.
Keep 10500102 unresolved if the stock pool abstains. No use of
the extra projection for proposal. A lower bit count alone cannot
authorize delivery.
