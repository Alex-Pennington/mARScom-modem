# 1022 · Bracketing probes leave both Playback sites wrong

December 29 · Sindri · P0 I22-P · preliminary 150S.
Reject a common phase correction inferred from either adjacent probe
on the [1021](whole1021-results.md) target. Keep both coded positions.

[Trace](probe1022.py) copies the scrambler state at each known segment
and removes the expected sequence including Walsh 7 and 4 on frames
34 and 35 of each 36-frame block. The four repeats of 1416 are in
patterns 286, 287, 258, 259. The first two cross the D1/D2 region.
Site 1417 maps to 269, 276, 277, 277. Project each signed symbol on
the phase of the preceding or following 20 known symbols independently.
All four stock decisions, bytes and 18,720 repeat values per replay
matched. No modified decode.

| Noisy seed | Native sums at 1416 / 1417 | Preceding | Following | Negative repeats native / preceding / following |
|---|---|---|---|---|
| 10030101 | +.74735 / +.21042 | +1.03283 / +.06984 | +.58661 / +.30334 | 1 / 2 / 2 |
| 10030102 | −.16615 / −.08158 | −.26326 / −.12949 | −.29135 / −.10309 | 5 / 5 / 5 |

Neither side fixes either target sum. A common convex combination
of these two projected sums must remain negative. This bound does
not cover nonlinear interpolation or separate weights by symbol.
Both intact controls had eight positive projections under all three
methods. Maximum absolute probe phase was below 0.052 degrees intact
versus 49.43 and 26.57 degrees respectively under noise.

Use [1003 setup](fresh1003-results.md#reproduction), then
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/probe1022.py "$D" "$FRESH"`.
Require exact signs and displayed sums within 0.00001. Next inspect
the same received symbols before and after decision feedback. Require
alignment to both intact references and no truth in the equalizer.
