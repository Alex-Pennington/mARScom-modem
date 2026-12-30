# 603az · Correct word absent and prediction favors the wrong word

December 29 · Sindri · P0 I20 · Preliminary [reachability test](ending603ay-results.md#next-check-603az).
The [observer](reach603az.py) scores the reference after the proposal
and prediction margin are fixed. All four normalized prediction
outputs match the archive. On the specified blocks both actual words
match the initial and proposed words respectively. Positive gaps
favor truth. Each pair of gaps compares truth to prediction then stock.

| Seed · block | Minimum distance all / top eight | Fit gaps | Prediction gaps |
|---|---|---|---|
| 4807938 · 3 | 4 / 17 | +0.00909541, +0.00377274 | −0.00942718, +0.03356896 |
| 4809573 · 3 | 0 / 19 | 0, −0.00332065 | 0, +0.03225239 |
| 4901320 · 1 | 0 / 8 | 0, −0.01278714 | 0, +0.03320173 |
| 4903740 · 0 | 0 / 0 | 0, −0.00054176 | 0, +0.02314893 |

On 4807938 two different words each have 22 errors and differ from
each other by 22 bits. No ranked parent reaches truth at radius two,
even if the shortlist includes every parent. Although fit would select
truth over both, the prediction veto would still reject it. All three
exact controls benefit from rejecting a better-fitting stock word.
Reject both simple expansion and removing the veto. The full list
includes the initial decision. A distance of zero on controls does
not imply independent support.

After [scratch setup through order523](lineage603-results.md#reproduction)
require exact distances and absolute tolerance 0.000001 on gaps.

~~~sh
python3 -B "$PYTHONPATH/reach603az.py" "$PWD/wid0-exports" reach603az
~~~

## Next check 603ba

Without a reference in the receiver, inspect every distinct already
visited word on these four disputed blocks. Flag if any word strictly
beats the initial decision on both fit and prediction. Require only
4807938 flagged, the native best fit reproduced, and all archived
outputs unchanged. Test for uncertainty only. Do not substitute words.
