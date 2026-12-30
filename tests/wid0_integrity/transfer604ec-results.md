# 604ec · Five repairs and one wrong substitution on separate words

December 30, 2026 · Sindri · P0 I01 / I04 / R03 · preliminary

**Reject direct substitution.** The neighbor predictor retains all
69 correct stock words and places five of six damaged references
first. At 4803416/6 the correct word is absent. The proposed change
reduces 26 errors to 17 but still leaves a different wrong payload.
Fixing 4803416/2 alone cannot repair that message.

[Plan](neighbor604eb-results.md#next-check-604ec) · [transfer](transfer604ec.py)
· [scorer](neighbor604eb.py) · [tests](test_transfer604ec.py).

| Subset | Seed / block | Errors stock → shadow | Stock rank | Truth rank |
|---|---|---:|---:|---:|
| 604dw | 4801523 / 2 | 27 → 0 | 626 | 1 |
| 604dy | 4803416 / 2 | 22 → 0 | 47 | 1 |
| 604dy | 4803416 / 6 | 26 → 17 | 7 | absent |
| 604dy | 4800705 / 1 | 16 → 0 | 48 | 1 |
| 604dy | 4903733 / 0 | 17 → 0 | 1,112 | 1 |
| 604dy | 4902175 / 2 | 23 → 0 | 162 | 1 |

On 604dw, 33/34 → 34/34 exact words. This excludes each actual
recovery call, including the other error on 4801523. On 604dy,
36/41 → 40/41 exact words. The two subsets are disjoint from
604eb. Selection used known archive strata. No independent receiver
or message-level acceptance claim.

A soft-path sum of order 200,000 triggered a 1.46e−10 absolute
roundoff discrepancy in the list cross-check. Large inputs to the
list generator now scale down by a common exact power of two.
Check bit-exact round trip and keep the absolute tolerance. This
leaves candidate ordering and the separate prediction score unchanged.
Retained the first ten completed comparisons and resumed at 4805598/1.

## Reproduce

Prepare B with [604dv](consensus604dv-results.md#reproduce),
[604dw](bypass604dw-results.md#reproduce) and
[604dy](silent604dy-results.md#reproduce). Keep B outside Git.
Match counts, ranks and classifications exactly. 281 tests passed.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/transfer604ec.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest discover -p 'test_*.py')
~~~

## Next check 604ed

Sindri, I01 / R03. On 4803416/6 and its paired 4803416/2 control
audit the original and union masks with first and refined training
at width 24. Check nearest distance, coverage and rank the merged
set plus stock by the unchanged neighbor prediction. If truth is
absent, score it separately after selection to distinguish ranking
from missing proposals. Require both exact leaders without inserting
truth. Recheck all successful controls before any receiver claim.
