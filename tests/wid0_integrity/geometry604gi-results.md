# 604gi · Two center observations cannot rank the transmitted label first

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary diagnosis

[Plan](center604gh-results.md#next-check-604gi) · [Geometry check](geometry604gi.py)
· [Tests](test_geometry604gi.py) · [Paired data](frames604fy-results.md)

**On 4801966, symbols 17 and 33 use only the center finger.
No complex gain on that finger alone can make the transmitted
Walsh label a strict winner at either position.** On the exact
control 4808288, three center observations have the same limitation.
With the original additional fingers, all three correct labels
rank first under exact training in both frames. This identifies a
limit on individual observations. It does not establish the cause
of a full word error or show that selecting extra fingers is safe.

## Why gain alone cannot fix these labels

For one symbol, each of four labels gives a complex correlation.
The direct score projects it onto the fitted complex gain. If
the transmitted label lies strictly inside the triangle of the
other three, every projection is a positive weighted average of
their projections. At least one alternative scores as high for
any gain. Conversely, an exterior label can win for some projection,
though the receiver may never fit that direction.

The check solves for the three convex coefficients and checks
the residual. A second check uses the largest angular gap between
the rival vectors measured from truth and verifies a separating
projection for every exterior label. Ambiguous edges and degenerate
triangles stop the check. All 400 positions agreed across the
two tests and both frames. The frames differ by common per-symbol
phase rotations, so these are paired consistency checks.

## All interior positions in ten selected words

Entries give counts of labels scoring strictly above the transmitted
one, in symbol order, using the [exact training fit](teacher604gd-results.md).

| Seed | Symbols | Selected offsets by symbol | Center native / flat | Original native / flat |
|---|---|---|---|---|
| 4801966 | 17, 33 | {0}, {0} | 1, 1 / 1, 1 | 1, 1 / 1, 1 |
| 4808288 | 22, 33, 35 | {0, +2, +3}, {0, +2, +3, +4}, {0, +2, +3} | 2, 1, 2 / 1, 1, 2 | 0, 0, 0 / 0, 0, 0 |

The other eight words had no interior positions. The original
mask on 4808288 also produces an exact word. Center alone gives
23 errors in both frames. This does not attribute all 23 errors
to those three symbols. The original mask changes other positions
as well. The check uses transmitted labels to diagnose geometry.
It cannot screen messages before delivery.

## How much of the 4801966 score deficit does this explain?

The 25-bit wrong word differs from truth at 20 encoded symbol
positions, including both 17 and 33. Under fixed exact training,
symbol 17 contributes −65.155 native and −64.418 flat against
that rival. The remaining nine symbols in 10–19 still contribute
−70.788 and −80.759. Even omitting position 17 from the full
score leaves truth behind by about 10.286 native and 26.588 flat.
Position 33 actually favors truth over this particular rival by
13.391 and 11.839. A different label beats truth there.

| Region | Truth below some label, native / flat | Differing labels | Truth below the fixed rival, native / flat |
|---|---|---:|---|
| 10–19 | 4 / 4 | 5 | 3 / 3 |
| Remaining 30 | 9 / 10 | 15 | 7 / 7 |

The geometry rules out a strict center-only win at one of the
four problematic positions in 10–19. For the other three, the
choice of gain remains relevant. A change that favors a single
symbol may still lose against a different complete path.

## Reproduction

Run with the [604fy setup and optional export arguments](frames604fy-results.md#reproduction).
The analysis reused the ten stored observations. Compare counts
and indices exactly and margins within 0.001.

~~~sh
python3 -B -m unittest discover -p 'test_*.py'
python3 -B geometry604gi.py
~~~

## Next check 604gj

Sindri · P0 I01 / R03. On the same stored inputs add the fixed
offsets +2, +3 and +4 at symbols 17 and 33 only, first separately
and then together, retaining all original selections. Use exact
training in both frames. Apply the same masks to all ten signals,
including the seven prior exact-training successes. On 4808288
also remove the extra fingers only at 22, 33 and 35 as a reverse
control. Measure label ranks, the original 4801966 competitor
margin, complete word identity and new errors. Require correct
4801966 words in both frames without losing any previous exact
word before considering blind follow-up. The choice of positions
and offsets is post hoc. No reference-based release or submission.
