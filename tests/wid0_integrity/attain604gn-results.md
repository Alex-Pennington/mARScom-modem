# 604gn · Available finger scores rule out 55 of 67 triples

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary feasibility

[Plan](extent604gm-results.md#next-check-604gn) · [Analysis](attain604gn.py)
· [Tests](test_attain604gn.py)

**Twelve triples remain unresolved on 4801966. All include
symbol 16.** This is an optimistic bound under exact training,
with no observed repair. It allows a different choice of fingers
for each rival. Passing this screen does not supply a mask that
beats them simultaneously.

## Bound at the original second-pass gain

Take the 67 triples that can be corrected in both frames with
[forced labels](extent604gm-results.md). Their union covers
25 positions. Only the center was originally used at those
positions. Each has 16,384 supersets of the original selection.
Build all 409,600 local alternatives per frame once, holding
training, tracking and the complex observations fixed. Sum the
four metrics across selected fingers before recalculating both
soft bits. Verify the unmodified sum against the original fit.

For each legal wrong witness, the positions outside the chosen
triple give a fixed contribution. At each selected position take
the largest attainable truth-minus-witness bit margin over all
its masks. Sum these maxima with the fixed contribution. If
even one rival gives a bound below −1e−8, no additive mask on
the triple can make truth win. Check original witness scores
in trellis order before using them.

| Frame | Strict witnesses | Excluded | Unresolved | Largest upper bound |
|---|---:|---:|---:|---:|
| Native | 112 | 50 | 17 | +174.881 |
| Flat | 119 | 55 | 12 | +122.778 |

The highest bound is at (16, 19, 22) in each frame. Both
frames leave the following 12 triples possible under the bound.
Each pair below is joined by 16.

| Other symbol | Remaining choices |
|---|---|
| 15 | 17, 22 |
| 17 | 19, 22, 30, 37 |
| 19 | 22, 26 |
| 22 | 26, 27, 30, 34 |

## Reproduction

Use [604fy setup](frames604fy-results.md#reproduction) with
optional export checks. This analysis reused the 4801966 arrays
and [604gm](extent604gm-results.md) certificates. The script
generates those certificates when run standalone. Verify exact
counts, the 12 triples and margins to 0.001. All 13 targeted
tests passed. The mask rows are arithmetic on one word, with
no new signals or delivery comparison.

~~~sh
python3 -B -m unittest test_attain604gn test_extent604gm test_third604gl test_force604gk
python3 -B attain604gn.py
~~~

## Next check 604go

Sindri · P0 I01 / R03. For these 12 triples require one set of
additional fingers per site shared between frames. Keep candidates
undominated on the four soft values signed toward truth (two
bits per frame). Check all retained combinations against the
verified witness set, then require a strict full closed-path
win in both frames under the same masks. A new strict wrong
winner can eliminate further choices. Report ties or unsupported
cases separately. If any masks work, treat them as a diagnostic
upper limit since the search knows truth. No blind candidate.
