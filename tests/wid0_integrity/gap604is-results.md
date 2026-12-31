# 604is · The score gap can favor a wrong payload even on an exact control

December 30 · Sindri · P0 I01 / R03 · preliminary diagnostic.

**Reject the normalized gap.** Only two of five words separated.
At 40126433/5 the smaller wrong gap exceeded the larger correct
gap. At 4909157/3 one path supporting a 23-bit error also exceeded
both correct gaps. Neither stock output changed.

## Frozen comparison

[Plan](erase604ir-results.md#next-check-604is) ·
[scorer](gap604is.py) · [tests](test_gap604is.py).
Keep the four [604ir paths](erase604ir-results.md) per word in
their original order. Find the two highest scoring distinct closed
words. Divide their score difference by the sum of absolute soft
values. A tie gives zero. A zero denominator invalidates the check.
Require the smaller correct gap to exceed the larger wrong gap on
every word. Compare exact fractions before rounding.

| Seed / word | Correct gaps in millionths | Wrong gaps in millionths | Separated |
|---|---:|---:|---|
| 40126412 / 8 | 6,375 and 8,714 | 11 and 16,338 | No |
| 40126433 / 2 | 13,009 and 13,615 | 4,663 and 7,154 | Yes |
| 40126433 / 5 | 1,694 and 10,243 | 19,474 and 37,893 | No |
| 4803671 / 6 | 16,980 and 18,200 | 11,286 and 16,457 | Yes |
| 4909157 / 3 | 5,326 and 5,758 | 5,958 and 926 | No |

For each failure a wrong path also matched or exceeded a correct
path in both gap and [single-digit retention](erase604ir-results.md).
Any rule nondecreasing in both values would fail strict separation.
These 20 selected paths share four signals. This compares evidence
strength under fixed training, with no estimate of live reliability.

## Checks and reproduction

Retain two prefixes per state for each start. Two paths at the
same state have identical available continuations, so a third
prefix cannot improve the best two scores. Include both closed
finalists from the winning start. All 20 observed runners-up came
from other starts. A constructed exhaustive example checks the
same-start case. Verify the original winner, independently recode
and score both finalists, and check the second word with the
[604im suffix search](depth604im-results.md). Each had exactly one
word ahead and no tie.

Use the [604im environment](depth604im-results.md#reproduction)
in tests/wid0_integrity. The analysis used only stored 604im and
604iq observations. A clean checkout recreates the four fixtures
in temporary storage.

~~~sh
python3 -B -m unittest test_gap604is test_erase604ir test_plurality604iq
OPENBLAS_NUM_THREADS=1 python3 -B gap604is.py
~~~

## Next check 604it

Sindri · P0 I01 / R03. Can any independent mixture of raw and
compensated soft values per transmitted Walsh digit make truth
the unique winner on the ten wrong paths? Keep a common weight
for the two bits of each digit. Allow different weights across
paths as an optimistic bound. Verify any proposed winner over
the entire closed trellis. Certify impossibility by an exact
rival advantage for every allowed mixture. Count uncertified
cases as unresolved. Require access on all ten and validate
the original ten correct paths as positive controls. Diagnostic
use of known truth only, with no receiver policy or new signals.
