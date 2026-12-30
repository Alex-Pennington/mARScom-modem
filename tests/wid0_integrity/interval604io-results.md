# 604io · A 0.36538% compensated weight ends the only exact raw win

December 30 · Sindri · P0 I01 / R03 · preliminary diagnostic.

**Reject uniform mixing of the two views as a source of additional
correct winners on 40126412/8.** One fixed rival per training path
beats truth throughout the interval on 1,535 of 1,536 paths. The
rival can differ between paths. On the remaining path, state 41
rank 24, truth first ties an 11-bit error at 0.36537913%
compensated weight. Above that point this rival beats truth.
This is a retrospective result on a single damaged word. The
receiver still returns its original 17-bit error there.

## Continuous interval check

[Plan](blend604in-results.md#next-check-604io) ·
[analysis](interval604io.py) · [tests](test_interval604io.py).
Pair by word, label and visit from [604im](depth604im-results.md).
Let t be the compensated fraction. Form (1−t) raw + t compensated
after demapping, with the same t on all 80 soft inputs of one path.
This differs from [604if](midpoint604if-results.md), which halves
the estimated phase before rescoring. Use a single common binary
denominator across both endpoints of each path.

For each path except the raw win, select the rival with the largest
minimum endpoint advantage from the [604in pool](blend604in-results.md).
Check its gap strictly positive at both ends using integer products.
Linearity excludes truth over the entire segment, even if t can
differ between paths.

On the raw win, start with the compensated winner. Solve for its
tie with truth using rational arithmetic. At that point, if any
word is strictly better, use the best such word to tighten the
upper bound. After three steps the full closed trellis confirmed
exactly two tied best words. Truth wins uniquely at zero, hence
uniquely up to the tie by linearity. The tying rival wins over
truth thereafter. The verified first tie lies between 0.3653791%
and 0.3653792%.

| Compensated weight | 0% | 1% | 5% | 50% | 100% |
|---|---:|---:|---:|---:|---:|
| Errors in best word at 41/24 | 0 | 11 | 11 | 28 | 25 |

The 1% and 5% winners were the same rival. At half weight the
first paired exact path on each control remained a unique exact
winner. The state/rank pairs were 0/2 at 40126433/2, 5/5 at
40126433/5, 0/3 at 4803671/6 and 0/2 at 4909157/3. These
selected controls check the arithmetic and do not estimate rates.

## Reproduction

Use the [604im setup](depth604im-results.md#reproduction) from
tests/wid0_integrity. Analysis reused the same four cached signals.
A fresh checkout regenerates them in temporary storage. The
integer trellis check uses unbounded Python integers and verifies
scores, winning paths and ties against short exhaustive examples.

~~~sh
python3 -B -m unittest test_interval604io test_blend604in test_depth604im
OPENBLAS_NUM_THREADS=1 python3 -B interval604io.py
~~~

## Next check 604ip

Sindri · P0 I01 / R03. Test a single change of view in transmitted
Walsh digit order, in both directions at all 39 internal boundaries
of 40126412/8. Keep both soft bits of a digit together. Use only
the original scores. Check every exclusion by a strictly better
word, and run the exact trellis on survivors. Require a new unique
correct winner outside 41/24 to establish extra access. Keep
41/24 separate and check the first paired control paths at the
middle boundary in both directions. No receiver decisions.
