# 604in · No convex average of the compensated scores reaches the top 24

December 30 · Sindri · P0 I01 / R03 · preliminary diagnostic.

**At least 29 distinct wrong words stay ahead of truth in every
blend at 40126412/8.** Seven fixed words beat truth on every path.
Another 22 disjoint pairs each guarantee one additional word.
The correct word ranks **at best 30th** after averaging the
compensated soft values. This bound concerns one selected word.
It does not change the receiver or the original delivery.

## Evidence and scope

[Plan](depth604im-results.md#next-check-604in) ·
[calculation](blend604in.py) · [tests](test_blend604in.py).
Use only the retained [604im](depth604im-results.md) observations.
The 1,536 compensated lists individually exclude truth through
depth 256. That bound also rules out a compensated-only list at
those depths. It gives no exact rank above 256 and does not
automatically extend to averages.

Truth itself was absent from the original 1,536 training labels.
The nearest differed by ten bits. The smallest compensated
winner-minus-truth deficit was 205.628629 in native additive score
units at training state 40, rank 15. That winner still differed by
21 bits. Scores here are exact sums of the signed binary64 soft
values. The comparison uses the same units across paths.

For each word, pool distinct wrong first choices in either view
and all 820 one- and two-bit variants of truth. Each rival's score
minus truth is linear in the 80 soft inputs. On the target, seven
of 1,383 rivals have a strictly positive minimum difference across
all paths. Each is a compensated first choice somewhere. Their
bit errors are 12, 20, 21, 21, 21, 23 and 26. None is a one- or
two-bit variant. A follow-up check found zero additional universal
winners among 5,656 new one- or two-bit variants of those seven.

After setting the seven aside, match unused rivals into pairs.
Require the **sum** of their two differences to be positive on
every path. For any one nonnegative weighting summing to one,
this sum remains positive, so at least one member must win over
truth. The winning member may depend on the weighting. No word
is reused. A greedy search found 22 pairs. The resulting bound
is sufficient to reject depth 24. No optimality claim.

## Checks and limits

- Screen in floating point, then verify every claimed strict sign
  using integers with a common binary denominator per path.
  Witness at least one nonpositive difference for each excluded
  single rival.
- Check all nine other word/view combinations. Each has a native
  training path where truth is the unique best closed word, verified
  against the entire trellis. This includes raw 40126412/8, both
  views of 40126433/2 and /5 and both views of the two separate
  exact controls 4803671/6 and 4909157/3.
- A single set of path weights must apply across all soft values.
  Symbol-dependent weights, a change before demapping or a blend
  with raw evidence are outside this bound. No population estimate.

Use the [604im setup](depth604im-results.md#reproduction) in
tests/wid0_integrity. A clean checkout regenerates only those four
signals. Analysis here used the cached observations.

~~~sh
python3 -B -m unittest test_blend604in test_depth604im
OPENBLAS_NUM_THREADS=1 python3 -B blend604in.py
~~~

## Next check 604io

Sindri · P0 I01 / R03. On each fixed training path of 40126412/8
mix the raw and compensated soft values after demapping. Bound
the full interval from raw to compensated using exact inequalities
against rival words. Test whether any path other than state 41
rank 24 admits truth as a best closed word at an interior weight.
Reject extra access only if every other path is strictly excluded
throughout. Check the original raw hit and test 1%, 5% and 50%
compensated weight there. Use both damaged words at 40126433 and
the two exact recoveries as positive controls at half weight.
Verify positive witnesses against the full trellis. No substitution.
