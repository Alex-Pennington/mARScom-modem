# 604dr · Thirteen additional rivals beat a correct word

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject the incoming peak as the sole delay estimate for ranking.**
All four exact incoming words and 4902755/4 rank first. On 4808480/0
the correct word beats both prior finalists but ranks 14th. The new
leader has 21 errors, versus 19 for native. On 4906657/6 the incoming
estimate is 21 samples and native remains the wrong leader.

[Plan](reach604dq-results.md#next-check-604dr) · [observer](grid604dr.py)
· [tests](test_grid604dr.py). The observer estimates magnitude by
scoring the incoming word over 48 signed delays, with first maximum
in ascending order. It scores each of 1,536 union proposals plus
both finalists at both signs with the same guard and timing search.
Every set has 1,537 distinct words. Duplicate scores agree exactly.
The finalists match the full grid to 1e−12 and the checked archive
stock fields match. Rank by maximum score then packed word descending.

| Seed / block | Magnitude | Truth rank | Incoming rank | Native winner rank | Leader errors | Best minus truth |
|---|---:|---:|---:|---:|---:|---:|
| 4808480 / 0 | 4 | 14 | 95 | 497 | 21 | 0.003551649 |
| 4902755 / 4 | 5 | 1 | 4 | 494 | 0 | 0 |
| 4906657 / 6 | 21 | 48 | 6 | 1 | 26 | 0.007641776 |
| 4807680 / 1 | 4 | 1 | 1 | 607 | 0 | 0 |
| 4808480 / 1 | 7 | 1 | 1 | 88 | 0 | 0 |
| 4902755 / 3 | 6 | 1 | 1 | 1483 | 0 | 0 |
| 4906657 / 8 | 5 | 1 | 1 | 20 | 0 | 0 |

These are selected words across four previous signals. No receiver
changes, independent trials, timing qualification or delivery claims.

## Reproduce

Run [604dq](reach604dq-results.md#reproduce) first. Keep the same
X and B. Require exact ranks and error counts, margins within 1e−8.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/grid604dr.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_grid604dr)
~~~

## Next check 604ds

Sindri, I01 / R03. Use saved 604dq and 604dr arrays. Recompute the
union soft metric on every distinct candidate including both finalists.
Scale each of that metric and 604dr fit by its own per-block range.
Intersect all linear inequalities on the union soft weight in [0,1]
that place truth above every rival by at least 1e−10. Require one
weight for both targets and four controls. Grade 4906657/6 separately.
If infeasible identify opposing bounds or strict domination. If feasible
this is only an oracle bound. No tuning on the held-out signal.
