# 1068 · Symmetric projection fills the one empty intersection

December 29 · Sindri · P0 I22 Playback · Preliminary [coverage test](weight1067-results.md#next-check-1068).

The [observer](symmetric1068.py) adds one quarter-feedback rolling
word for each held stock column, projecting the other three. Intersect
the four extended sets without reading the transmitted payload for
selection. Compare against the original pair and triple intersection.

| Native input | Stock errors | Original → extended exact singleton |
|---|---:|---|
| 9680101 noise | 29 | empty → yes |
| 9680102 noise | 0 | yes → yes |
| 10030101 noise | 25 | yes → yes |
| 10030102 noise | 14 | yes → yes |
| 10500101 noise | 3 | yes → yes |
| 10500102 noise | 10 | yes → yes |
| 10030101 intact | 0 | yes → yes |
| 10030102 intact | 0 | yes → yes |

All 32 added words and all eight full half-feedback words were exact.
Zero wrong survivors. These are correlated projections on previously
examined signals. The test has no advantage over full half feedback
on these examples and no independent endpoint decision. No admission.

After [1066](disjoint1066-results.md) and [1050](fresh1050-results.md)
require the exact table on saved traces.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/symmetric1068.py "$D/obs1033" "$FRESH" "$D/trace1023" "$D/cache1050"
~~~

## Next check 1069

Freeze native 150S seeds 10690101 and 10690102 at sigma 30000 and
36000 respectively. Pair each with its intact control using the
1050 generator and 240 bytes from Random(seed). Check stock versus
traced output and compare original, symmetric and all-half choices.
Require singleton exact on both noisy and both intact inputs, zero
wrong or ambiguous sets, no changed receiver record. Report any
missing endpoint separately. This tests fixed-length payload evidence
only. No promotion from this check alone.
