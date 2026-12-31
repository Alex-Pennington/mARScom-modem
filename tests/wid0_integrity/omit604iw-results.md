# 604iw · Removing one interval leaves the hardest word ambiguous

December 30 · Sindri · P0 I01 / R03 · preliminary sensitivity analysis.

**Reject a single common omission.** None of 819 spans puts truth
uniquely first on 40126412/8 even if the answer is known. At best
it ties 97 other words for first. Its best rank without a tie is
sixth. For omissions of ten digits or fewer the best rank is 26.

[Plan](companion604iv-results.md#next-check-604iw) ·
[implementation](omit604iw.py) · [checks](test_omit604iw.py).
Keep the fit and all [604iv](companion604iv-results.md) proposal
lists fixed. Subtract each interval's contribution to the companion
score in transmitted digit order, using exact integer differences.
The 40 possible starting digits and 40 possible ending boundaries
give 820 nonempty nonwrapping intervals, including the excluded
whole word. Rank counts strictly better proposals plus one. Ties
include the reference. Minimize rank first and then tie size.

| Seed / word | Original rank | Best rank / ties | Unique wins / 819 | Shortest omission | Single-digit wins / 40 |
|---|---:|---:|---:|---:|---:|
| 40126412 / 8 | 166 | 1 / 98 | 0 | none | 0 |
| 40126433 / 2 | 1 | 1 / 1 | 367 | 1 | 39 |
| 40126433 / 5 | 4 | 1 / 1 | 18 | 1 | 3 |
| 4803671 / 6 | 1 | 1 / 1 | 339 | 1 | 40 |
| 4909157 / 3 | 1 | 1 / 1 | 344 | 1 | 39 |

Exploratory intersection on the other four lists gives 14 shared
spans, including single digits 0, 16 and 23 (zero-based). Choosing
one after looking at the labels cannot establish generalization.
The additional damaged word 40126433/6 is outside this recovery
path. No whole-message gain or independent trials here.

## Reproduction

Use the [604iv setup](companion604iv-results.md#reproduction).
The calculation reused stored path pairs and winners. Reproduction
from source regenerates the inputs. The [604iu scope note](reach604iu-results.md#scope-clarification--december-30)
records a separate cross-check. The encoded winners agreed with
the exact trellis scores at all 20 favorable and 10 adverse anchors.

~~~sh
python3 -B -m unittest test_omit604iw test_reach604iu
OPENBLAS_NUM_THREADS=1 python3 -B omit604iw.py
OPENBLAS_NUM_THREADS=1 python3 -B reach604iu.py
~~~

## Next check 604ix

Sindri · P0 I01 / R03. Does the maximum-support rejection at
40126412/8 survive coupling the two bits of each digit? Try to
construct at least 255 unique wins for the same wrong word using
one raw or compensated choice per digit and path. Keep its cut-24
wins and on remaining paths favor its signed pair sum. Compare
against the 254 upper bound for truth in the larger family.
Independently verify new witnesses. Stop short of an impossibility
claim if this construction falls short. No receiver or signal changes.
