# 604bg · Phase proposals leave two targets outside a depth of 24

December 30 · Sindri · P0 I01 / I04 · Preliminary [proposal check](phase604bf-results.md#next-check-604bg).
**Reject center-only phase lists as a complete repair.** Neither
teacher places any of the three missing words in the top two
per start. With 24 per start only refined labels on 4802302
include truth. Even with a fitted ranking score, a missing word
cannot win.

The [first comparison](proposals604bg.py) adds closed paths from
first and refined training, center finger only, to the unchanged
604be blind pool. Keep the discovery-only 604bf weights fixed.
Positive margins favor a rival. The last two columns count wrong
words strictly ahead of truth and show the largest normalized
score difference at depth two.

| Seed / block | New words | Fewest bit errors first / refined | Rivals ahead before → after | Margin |
|---|---:|---:|---:|---:|
| 4803830 / 9 | 245 | 14 / 13 | 0 → 11 | +0.039946 |
| 4802302 / 4 | 242 | 3 / 7 | 0 → 0 | −0.000898 |
| 4905275 / 1 | 221 | 12 / 10 | 0 → 0 | −0.018781 |
| 4803156 / 1 | 249 | 12 / 4 | 0 → 0 | −0.071211 |
| 4904881 / 0 | 223 | 10 / 10 | 0 → 0 | −0.103503 |
| 4906350 / 9 | 250 | 13 / 14 | 5 → 36 | +0.056581 |

Refitting across all six gives a worst margin of −0.042211
(discovery alone −0.044192, controls alone −0.124920). This
finite set still permits a common weighting if given the answers.
The discovery fit already fails on one of its training blocks
when challenged with new rivals. Do not use either fit.

## Depth check

[Rank](depth604bg.py) is conditional on the correct start. Each
teacher supplies a separate list of 24 paths for each of 64
starts. The nearest distance here uses all starts per teacher.

| Seed / block | First rank | Refined rank | Nearest first / refined |
|---|---:|---:|---:|
| 4803830 / 9 | 13,153,155 | 4,758,526 | 9 / 10 |
| 4802302 / 4 | 26 | 7 | 3 / 0 |
| 4905275 / 1 | 141 | 81 | 8 / 6 |
| 4803156 / 1 | 1,559 | 114 | 4 / 1 |
| 4904881 / 0 | 1,090 | 462 | 4 / 3 |
| 4906350 / 9 | 7,379,626,985 | 2,004,673,069 | 11 / 8 |

The prior floating tolerance could not isolate the target on
4906350. The [integer counter](integer604bg.py) represents each
binary64 soft value exactly, joins forward and backward halves
by state and bounds the discarded low parts of each partial sum.
It resolves every ambiguous comparison with full integers and
counts ties explicitly. All 12 ranks are unique. The first ten
agree with the earlier floating check. This measures rank on
these fixed soft inputs only.

## Frozen score at depth 24

The [wider comparison](score604bg.py) combines both depth-24
lists with the unchanged raw pool and scores with the fixed 604bf
fit. The one newly available target loses to three rivals.
On exact control 4906350 truth is present via the raw pool but
loses to 183 rivals. No decoder substitutions were run.

| Seed | Distinct words | Nearest errors | Rivals ahead | Margin | Winner errors |
|---|---:|---:|---:|---:|---:|
| 4803830 | 4888 | 9 | 85 | +0.073223 | 21 |
| 4802302 | 4739 | 0 | 3 | +0.013736 | 8 |
| 4905275 | 4624 | 6 | 0 | −0.006351 | 23 |
| 4803156 | 5001 | 1 | 0 | −0.057259 | 17 |
| 4904881 | 4554 | 0 | 0 | −0.081396 | 0 |
| 4906350 | 5043 | 0 | 183 | +0.058969 | 15 |

Use [604ax](source604ax-results.md) captures outside Git with
[604bf](phase604bf-results.md) versions. Require all counts and
ranks exactly, numerical margins within 0.00001.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/wid0_integrity/proposals604bg.py "$SOURCE604AX"
python3 -B tests/wid0_integrity/depth604bg.py "$SOURCE604AX"
python3 -B tests/wid0_integrity/score604bg.py "$SOURCE604AX"
(cd tests/wid0_integrity && python3 -B -m unittest test_integer604bg)
~~~

## Next check 604bh

Sindri, I01 / I04. For 4802302/4 trace the three outranking
words to their teachers and decompose the fixed margin by lag.
Test whether deleting a single lag with coefficients otherwise
unchanged makes truth the unique winner against the entire fixed
list. Check all eight omissions on 4904881 and 4906350, where
truth is also represented. Report every reversal. Reject any
omission that loses either control. No fitting or substitution.
