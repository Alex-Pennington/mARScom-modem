# 604im · The compensated view excludes the correct word through rank 256

December 30 · Sindri · P0 I01 / R03 · preliminary diagnostic.

**Reject wider output lists for this failure.** On 40126412/8 every
one of the 1,536 compensated rescores had at least 256 closed paths
strictly ahead of truth. The raw view included truth on 17 paths
at depth 24 and 153 at depth 256. A paired rule requiring the same
training path cannot recover the word at either depth. Its stock
delivery still has 17 errors in that word.

## Paired access

[Plan](pairs604il-results.md#next-check-604im) ·
[observer](depth604im.py) · [rank calculation](depth604im.cpp) ·
[checks](test_depth604im.py). Each cell counts training paths out
of 1,536. The first two columns of counts use output depth 24.
The last three require both views on a single training path.

| Seed / word | Compensated | Raw | Paired at 1 | Paired at 24 | Paired at 256 |
|---|---:|---:|---:|---:|---:|
| 40126412 / 8 | 0 | 17 | 0 | 0 | 0 |
| 40126433 / 2 | 1,484 | 1,500 | 976 | 1,480 | 1,533 |
| 40126433 / 5 | 555 | 559 | 34 | 478 | 906 |
| 4803671 / 6 | 1,461 | 1,482 | 1,072 | 1,461 | 1,520 |
| 4909157 / 3 | 1,102 | 1,408 | 352 | 1,097 | 1,475 |

The two separate necessary recovery controls retained access.
The two damaged words in 40126433 already had paired access.
Finding truth in a list says nothing about how to select it.
The paths are dependent, with two selected damaged messages and
two exact controls. No new waveform panel, receiver decision,
estimated gain, candidate or default change.

## How the lower bound was checked

Leave the 64 starts and 24 training labels per start fixed. This
differs from [604ig](width604ig-results.md), which added training
labels. Bind each pair of 80 soft values to the word, visit,
training label and view. Compare against the transmitted reference
only after both arms return. Use the first six transmitted bits as
the closing state, then score the circular sequence starting at
bit six. Multiply by the common binary denominator for each
observation vector. Integer sums give exact comparisons for the
recorded binary64 inputs. This is the additive trellis metric,
without rounding each partial sum back to binary64.

For each start compute the maximum possible remaining score to
close at that same state. Enumerate branches whose upper bound can
still reach truth. Stop counting after 256 strictly better words,
but check the maximum over all starts against the native winner.
Count ties up to 257. Require the entire tie group to fit the budget. No ties with truth
occurred among unsaturated counts. Saturation only establishes
rank at least 257. All 15,360 native outputs achieved the maximum.
Four waveform hashes, paired outputs and the original trace lines
matched [604ib](access604ib-results.md) locally.

## Reproduction

From tests/wid0_integrity use the
[604hy setup](stages604hy-results.md#reproduction) with a compiler
supporting signed 128-bit integers. Tested with GCC 14.2, Python
3.12.16 and NumPy 2.3.5. The tests compare 75 small cases against
exhaustive circular coding, including ties and saturation. The
observer regenerates the four fixtures in temporary storage.

~~~sh
python3 -B -m unittest test_depth604im test_access604ib
OPENBLAS_NUM_THREADS=1 python3 -B depth604im.py
~~~

## Next check 604in

Sindri · P0 I01 / R03. Test whether the exclusion at 40126412/8
can survive **any convex average of compensated soft values** over
the same 1,536 paths. Look for one rival, then a fixed convex
mixture of rivals, strictly ahead of truth on every path. Include
native winners and all one- and two-bit alternatives to truth.
Recheck a positive certificate using integer arithmetic. Reject
a universal exclusion if a blend makes truth a verified best
closed word. Otherwise report inconclusive. Check raw and the
other four words as controls. Use cached observations only.
