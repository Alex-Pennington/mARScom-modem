# 604al · A positive margin in every omission still selects damaged words

December 30 · Sindri · P0 I01 / R04 · Preliminary [frozen check](quarters604ak-results.md#next-check-604al).
**Reject the minimum-margin rule.** The [observer](worst604al.py)
ranks 1,536 coherent candidates using the weakest of four prediction
margins against native. Each omission removes ten symbols from
the score with fits fixed. Only a strictly positive minimum can
displace native. Ties between candidates favor the larger packed word.

| Seed / block | Positive stock / flat | Best minimum | Truth minimum | Native → shadow errors |
|---|---:|---:|---:|---:|
| 29126416 / 2 | 155 / 166 | 0.012235576 | −0.002920121 | 16 → 19 |
| 29126415 / 0 | 51 / 55 | 0.017086735 | 0.017086735 | 23 → 0 |
| 4804272 at 1 ms / 0 | 276 / 324 | 0.013210913 | 0.008772265 | 15 → 27 |
| 4810230 / 5 | 0 / 0 | 0 | 0 | 0 → 0 |
| 4900787 / 1 | 0 / 0 | 0 | 0 | 0 → 0 |

Margins and error counts agree across arms. The correct 1 ms word
beats native on every omission but loses to another candidate. On
29126415 block 4 retains [27 errors](shared604ad-results.md).
Neither known exact repair lost its word. No full recovery demonstrated.
Waveforms and normalized outputs matched the uninstrumented run.
These are selected local replays. No receiver change or new Pi grade.

From repository root with the [604ad setup](shared604ad-results.md)
and a fresh external directory, require exact counts and absolute
margin error at most 0.000001.

~~~sh
D=$(mktemp -d)
python3 -B tests/wid0_integrity/worst604al.py "$D"
(cd tests/wid0_integrity && python3 -B -m unittest test_worst604al)
~~~

## Next check 604am

For the same coherent pools including native, test whether one
word strictly outranks every other word on all four omission views.
Keep native on ties or any disagreement. Record each best-set size,
number of different winners, worst truth rank and selected errors.
Require retention on 29126416, exact choices on 29126415 block 0
and the 1 ms block, both controls preserved and output parity.
Reject on any failure. Compare only in shadow.
