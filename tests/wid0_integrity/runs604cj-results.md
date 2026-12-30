# 604cj · Available bits do not guarantee a short reconstruction

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject three runs from the first 24 words on 29126417 block 0.**
Each bit is correct somewhere in those 24 under both orderings and
both arms. Nevertheless, the best choice of three circular runs
still leaves six or seven errors. This is a bound using known truth.
It does not supply the decoder with the right choices.

## Method

Use the [604ci observations and frozen criterion](predict604ci-results.md#next-check-604cj).
Exclude the inserted word before any sort. Rank 8,095 distinct
visited words per arm by native score or mean of forward and reverse
prediction, maximizing over timing and breaking ties by descending
word. These are subsets **after** search.

For every start and length, find the fewest errors on that circular
arc over all permitted words. [The recurrence](runs604cj.py) appends
one arc at every possible split of the span, minimizing the total.
Starts wrap around bit 39. Empty arcs allow fewer runs. Sources may
repeat. Minimize over starts at length 40. Stop once the loss equals
the number of positions where every permitted word is wrong.
[Tests](test_runs604cj.py) compare all source assignments on small
circles and recheck the two-run bound against 604ci.

## Results

| Ranking | Arm | Words | Unanimously wrong bit positions | Errors with ≤3 runs | Minimum runs for exact |
|---|---|---:|---|---:|---:|
| Native | Both | 8 | 7, 12, 20 | 10 | Impossible |
| Native | Both | 24 | None | 7 | 10 |
| Native | Both | 64 | None | 5 | 7 |
| Prediction | 0 | 8 | 12 | 8 | Impossible |
| Prediction | 1 | 8 | None | 7 | 11 |
| Prediction | 0 | 24 | None | 6 | 7 |
| Prediction | 1 | 24 | None | 6 | 8 |
| Prediction | Both | 64 | None | 3 | 5 |
| Either | Both | 8,095 | None | 0 | 3 |

Positions are zero based in the packed recovery word. The first
prefix permitting exact three-run coverage is 154 under native scoring
in both arms and 232 / 233 under prediction. Prefix feasibility is
monotone, so binary search suffices. No extra waveforms were decoded.

**Exploratory alternatives.** Combining both sets of 24 per arm
gives 48 distinct words. Combining both arms gives 49. Each union
still needs six runs and leaves four errors with three runs. Greedy
selection starting with the best word and maximizing minimum Hamming
distance to earlier choices, breaking ties by score order, also fails.
With 24 such sources, three runs leave four errors under native
ordering in both arms and two / four under prediction. Do not
choose sources, boundaries or corrections using truth for delivery.

## Reproduce

Use the two scratch arrays from [604ci](predict604ci-results.md#reproduce).
Require the table and prefix counts exactly. Arm 0 uses native
compensation and arm 1 uses flat compensation on the same input.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/runs604cj.py" "$D"
(cd "$P" && python3 -B -m unittest test_runs604cj test_predict604ci)
~~~

## Next check 604ck

Sindri, I01 / R03. On 29126417 block 0 separate the original
1,537 proposals from the radius-two expansions in both arms. Use
the [604cd observer](alignment604cd.py) to recover visit order and
verify the union against the 604ci word IDs and normalized scores.
Determine whether exact three-run coverage is already possible on
the unexpanded set. Compare the first 24 native words from distinct
neighborhoods (greedily skip words within two bits of an earlier
choice) with the first 24 unexpanded words. Require exact coverage
within three runs from 24 in both arms before evaluating such a
proposal rule. Otherwise identify which expansions or longer runs
are essential and keep this as a coverage bound only. No new panel.
