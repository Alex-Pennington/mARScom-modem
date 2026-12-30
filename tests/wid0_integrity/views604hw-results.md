# 604hw · Both remaining wrong words were absent before the vote

December 30 · Sindri · P0 I01 / R03 · preliminary diagnosis

[Plan](history604hv-results.md#next-check-604hw) ·
[Instrument](views604hw.py) · [Checks](test_views604hw.py)

**Reject disagreement between views as the reason the correct word
is missing on these two signals.** Neither individual view contains
truth. Removing the same-training constraint, taking the union or
changing a ranking margin cannot recover either word. Only the
two positive controls include truth among the 1,536 training paths.

The observer records the training word and both rescorings in
transmitted order before agreement filtering. It compares to truth
after both receivers finish. Counts are dependent paths, not trials.

| Seed / word | Training | Compensated | Raw | Common | Same path |
|---|---:|---:|---:|---:|---:|
| 4903594 / 7 | 8 | 1 | 1 | 1 | 1 |
| 4908586 / 2 | 11 | 12 | 14 | 14 | 14 |
| 4805684 / 2 | 0 | 0 | 0 | 0 | 0 |
| 39126404 / 2 | 0 | 0 | 0 | 0 | 0 |

Entries are minimum 40-bit Hamming distances to truth. Common
requires a word in both views, possibly from different paths.
Same path requires both views to return that word on one path.

| Seed | Distinct compensated / raw | Distinct common / same path | Exact paths compensated / raw / paired |
|---|---:|---:|---:|
| 4903594 | 159 / 150 | 121 / 120 | 0 / 0 / 0 |
| 4908586 | 81 / 73 | 45 / 36 | 0 / 0 / 0 |
| 4805684 | 43 / 49 | 36 / 35 | 760 / 836 / 734 |
| 39126404 | 129 / 129 | 78 / 71 | 834 / 973 / 790 |

## Shortlist sensitivity

Rank shared words by path count and keep every boundary tie.
On 4903594 even the first 16 are all at least 17 bits away.
The nearest word has three votes, with 31 words above it and
ten tied including it. A nominal top 32 requires 41 words to
reach that neighbor without breaking ties. On 4908586 the first
eight get within 15 bits and the full set within 14. Both
controls rank truth uniquely first. Shortlist sizes are post hoc.
This is an access bound, not a decoding result.

## Reproduce

Use the [604ht setup](screen604ht-results.md#reproduction).
Run in tests/wid0_integrity. All four normalized arm pairs matched
the original returns, including reference and output bytes,
flags, endpoint and blocks. Exact gains stay in the prior tally.
These local observations on selected inputs are separate from
[ARM64 #104](arm604hu-results.md).

~~~sh
python3 -B -m unittest test_views604hw test_history604hv test_screen604ht
python3 -B views604hw.py
~~~

## Next check 604hx

Sindri · P0 I01 / R03. Separate missing coverage from ambiguous
one-bit edits. On the stored 604hw paths, expand all distinct
shared output words by one bit without selecting by truth.
Count distinct proposals and support for novel words from
different original words. Require at least two distinct parents
for a supported novel proposal. Compare with each single view
and check that original controls remain represented. Reject
support-based expansion for either residual without such a path.
Do not treat availability alone as an accepted repair.
