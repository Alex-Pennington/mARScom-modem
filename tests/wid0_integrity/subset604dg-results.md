# 604dg · Removing six intervals can reverse a repair before either harmful change

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject stability under interval removal.** Both harmful changes
survive every omission of up to six intervals. One subset of six
would reverse the correct repair on 4802051. No contiguous omission
through 120 ms reverses any decision.

[Plan](omit604df-results.md#next-check-604dg) ·
[enumerator](subset604dg.py) · [tests](test_subset604dg.py).
Using the identical pair and sample support from 604df, subtract each
subset's energies and maximize each word separately over the three
offsets. Check both extrema by summing retained contributions directly
within 1e−12. There are 313,885 subsets of sizes two through six per
pair, including 115 contiguous subsets. Single omissions were already
checked. No ties within 1e−12. A positive margin supports recovery.

| Seed | Recovery | First reversal | Minimum at six arbitrary | Minimum at six contiguous |
|---|---|---:|---:|---:|
| 4802051 | Corrects 13 bits | 6 | −0.000280631 | +0.012566880 |
| 4802654 | Damages 25 bits | >6 | +0.001405863 | +0.008217881 |
| 4906577 | Corrects 20 bits | >6 | +0.059714938 | +0.064437147 |
| 4903793 | Damages 18 bits | >6 | +0.006496979 | +0.018898089 |

Greater than six means untested beyond six. Three matched flat-arm
arrays are identical. 4906577 flat has no override. These overlapping
subsets are sensitivity checks on four fixed pairs, not trials. No
selector, receiver change or cluster candidate.

## Reproduce

With the [604df](omit604df-results.md#reproduce) scratch directory B,
require exact counts and margins within 1e−8.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/subset604dg.py" "$B"
(cd "$P" && python3 -B -m unittest test_subset604dg)
~~~

## Next check 604dh

Sindri, I01 / R04. Both harmful examples have 0.5 ms generated
spacing and both repairs have 2 ms. Check the actual generated and
estimated sample delays. On the four native fixed comparisons, hold
the score window constant and compare estimated delay against both
signs of generated spacing. Maximize over signs for each word.
Require both wrong changes reversed while retaining both repairs
to support a spacing explanation. Treat this as a diagnostic with
known generator information, never a receiver rule.
