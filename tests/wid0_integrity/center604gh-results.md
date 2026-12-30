# 604gh · The three off-center selections cannot separate the two words

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](mix604gg-results.md#next-check-604gh) · [Mask replay](center604gh.py)
· [Checks](test_center604gh.py)

**Keep the original mask.** On 4801966 all four masks produce
the same incorrect word with 25 wrong bits in both frames,
even under exact training. Removing off-center selections
also damages two of the seven accurate exact-training controls
in each frame. These are diagnostic words. No payload was changed.

## Why 4801966 does not move

The 40 center selections are present throughout. The only other
selections are offset +2 at symbol 8 and +7 at symbols 11 and 12.
At all three symbols the transmitted word and the wrong output
encode exactly the same two-bit label. Their score differences
there must be zero for the same fitted gains. This also explains
why the result can differ from [604ga](witness604ga-results.md),
which compared another rival with a different gain fit.

Removing +2 alone, +7 alone or both leaves each of the 40
pairwise contributions unchanged within 1e−9. Truth trails
the fixed competitor by 75.441 native and 91.006 flat on direct
score, and by 822.015 and 803.146 on the bit score. A third word
could have displaced that competitor. The closed-path replay
checks exact word identity and finds no such displacement.

## Ten matched inputs

The table shows bit errors under exact training, native / flat.

| Seed | Original selection | Center only | Result |
|---|---|---|---|
| 4801966 | 25 / 25 | 25 / 25 | Identical |
| 4808152 | 22 / 23 | 22 / 23 | Identical within each frame |
| 4808102 | 26 / 26 | 21 / 21 | Both changed by 27 bits, still wrong |
| 4902794 | 0 / 0 | 19 / 25 | Lost in both frames |
| 4808288 | 0 / 0 | 23 / 23 | Lost in both frames |
| Other five | 0 / 0 | 0 / 0 | All unchanged |

On 4808102 the bit margin against the old result becomes positive
(+102.429 native and +163.574 flat). Another wrong word wins.
On the two losses the comparison with the old result is zero by
identity because that result was truth. Never infer a correct
output just from a pairwise margin.

## Reproduction

Use the [604fy environment and optional checks](frames604fy-results.md#reproduction).
This analysis reused the same stored observations. Require
exact counts and margins within 0.001. Output lists seed, frame,
arm, number of selections, identity with the old output, distance
from that output, distance from truth and both score margins.

~~~sh
python3 -B -m unittest test_center604gh test_mix604gg test_pool604gf test_symbols604ge test_teacher604gd
python3 -B center604gh.py
~~~

All 13 targeted checks passed. No candidate.

## Next check 604gi

Sindri · P0 I01 / R03. Check the complex center correlations
before applying any gain estimate. A transmitted Walsh label
inside the triangle formed by the other three cannot strictly
win under any complex scalar gain. Test this geometric limit
on the ten stored inputs. Require matching classifications
between frames and independently verify by signed projections
or convex coefficients. For 4801966 separate symbols 10–19 from
the other 30, check actual label disagreements with the fixed
25-bit rival and report what the geometric limit can explain.
No claim about full-word decoding from individual labels.
