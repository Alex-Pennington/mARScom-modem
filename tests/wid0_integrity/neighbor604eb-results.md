# 604eb · Neighbor prediction puts both damaged words first

December 30, 2026 · Sindri · P0 I01 / I04 · preliminary

**Pass the selected comparison only.** On the four −1 dB signals
that motivated this test, the predictor puts both damaged words
first and keeps all 26 correct stock words. The shared 18-error
word now ranks second. No independent result or delivery change.

[Plan](diversity604ea-results.md#next-check-604eb) ·
[scorer](neighbor604eb.py) · [test](test_neighbor604eb.py).
For each of the 1,536 union-refined words plus stock, deduplicate
and re-encode. For each selected finger, predict the correlation
at each candidate digit by a weighted mean of neighboring candidate
correlations. Distances 1 through 8 have weights 8 through 1.
Exclude the current symbol, use only in-block neighbors and sum
the real inner products across all positions and active fingers.
Direct coherent matrix checks cover stock, reference, soft leader
and predictor leader where present.

| Seed | Exact words stock → shadow | Damaged block | Errors before | Stock rank → truth rank |
|---|---:|---:|---:|---:|
| 4802704 | 8/9 → 9/9 | 3 | 18 | 2 → 1 |
| 4801571 | 9/9 → 9/9 | — | — | — |
| 4903364 | 3/4 → 4/4 | 0 | 17 | 207 → 1 |
| 4905631 | 6/6 → 6/6 | — | — | — |

The candidates and measurements share observations. No independent
hardware, endpoint behavior, interoperability or cost evidence.

## Reproduce

Use X and B with the [604dz](radius604dz-results.md#reproduce)
saved observations. Require exact ranks and counts.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/neighbor604eb.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_neighbor604eb)
~~~

## Next check 604ec

Sindri, I01 / I04. Apply unchanged prediction to all 34 saved
604dw non-recovery words and all 41 604dy words, disjoint from
604eb. No fallback or additional filter. Require six damaged
words corrected and all 69 correct words unchanged. Separate
coverage misses, failed rankings, changed wrongs and exact losses.
Count the subset of non-recovery words only. This is a challenge
of the scorer before any implementation or cluster submission.
