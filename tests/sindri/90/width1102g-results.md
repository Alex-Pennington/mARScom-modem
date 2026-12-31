# 1102g · One more available frame can reverse playback credit both ways

December 30 · Sindri · preliminary · P0 I26.

**The same two counted discrepancies rejected an altered claim
at width 34 and allowed full credit at width 35.** The wider
partition put one discrepancy in each of two lines. A different
one-bit change had the opposite outcome when three previously
uncounted discrepancies became visible.

[Plan](carry1102f-results.md#next-check-1102g) · [driver](width1102g.py)
· [tests](test_width1102g.py) · [pinned decision loop](https://github.com/Alex-Pennington/mARScom-modem/blob/8f76186bf731eff936adc95262620fe333a9a300/third_party/m110-modem/test/rx/reencode_check.py#L696-L733)
· [open finding](https://github.com/Alex-Pennington/mARScom-modem/issues/96)

## Matched comparisons

For L = 19, 20 and 21 use clipped 600S payloads of 855, 900
and 945 bytes with no EOM. Byte i equals 101i + 197 modulo 256,
LSB first. Use each claim and the same encoder positions at
35L − 2, 35L − 1, 35L and 35L + 1 available frames. The first
two budgets give printed width 34, the last two give 35.
Adjacent budgets within each width held the decision fixed.

The table gives counted mismatches in the last two printed lines.
The same four rows held at all three lengths. Bit offsets start
at the penultimate physical block.

| Claim | Width 34 | Credit | Width 35 | Credit |
|---|---|---|---|---|
| Exact | 0, 0 | Full | 0, 0 | Full |
| 16 changes spanning the boundary | 0, 2 | None | 1, 1 | Full |
| Bit 359 alone | 0, 2 | None | 1, 4 | None |
| Bit 360 alone | 0, 0 | Full | 0, 3 | None |

The 16 changes use the reach-16 pattern from 1102f. At both
widths the same positions in physical frames 9 and 27 relative
to that block are counted. The one-frame increase changes which
line owns each. With a fixed limit of one per line this reverses
the outcome even though the counted evidence is identical.

At the central boundary, each length has **one gain and one loss
of unsupported credit**. The aggregate wrong count is unchanged.
All 12 exact controls passed. Of 36 altered comparisons, 12
were credited and 24 rejected. Equal-budget physical partitions
rejected all 36. No failed decoder flag was promoted. Both
strictness settings agreed with the supplied success flag.

## Limits and reproduction

The lengths were selected by inspecting the interleaver. They
are diagnostic fixtures, not an independent rate estimate.
The C++ encoder gives actual changed symbols. Frame agreements
and success flags are supplied to the original comparison loop
and report parser. Natural timing, probe errors, channel and
decoder behavior remain unmeasured.

Use the [1102d build](cancel1102d-results.md#reproduction) through
compiling the probe at 8f76186bf731eff936adc95262620fe333a9a300.
Then run

~~~sh
python3 -B "$p/width1102g.py" "$d" "$d/probe"
(cd "$p" && python3 -B -m unittest test_width1102g test_carry1102f test_phase1102e test_cancel1102d test_edge1102c test_scope1102b test_scope1102a)
~~~

Require 22 tests, every row and both physical and failure controls.
Keep the aligned no-EOM [600L case](carry1102f-results.md) separate.

## Next check 1102h

Sindri · P0 I26. Replace stipulated counts with clean symbol samples
from the pinned encoder, retaining the actual block-end D1/D2 probes.
At fixed alignment run the pinned equalizer, frame agreements and
window checks on both sides of the width change. Compare against
scrambler-only probe controls and physical partitions. Require no
unsupported credit or exact loss. Distinguish symbol-level exposure
from decoder outcomes.
