# 604co · Native score ascent misses every target from the nearest proposal

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject greedy one- and two-bit ascent.** Even starting at the
closest initial proposal chosen using the answer, none of five
wrong blocks reaches truth. The three [604cn](parent604cn-results.md)
targets that would win if supplied also fail. The decoder still
delivers the original outputs. No additional signal or candidate.

## Tests and decision

[Scratch observer](moves604co.py) checks baseline waveform and
output parity, original list order and exact score agreement on
repeat visits. Use the first nearest word in descending native
order, breaking score ties by larger word. Evaluate every subset
of its errors with the native two-path fit after the winner is
fixed. The restricted calculation allows only fixes to remaining
errors. Unrestricted ascent picks the best of 820 edits per step,
taking only strict improvements, up to five moves. All stopped
at local maxima before the cap.

| Seed / block | Start rank 0 / 1 | Greedy errors by step | Best errors correcting ≤2 per step | Minimum edit radius for strict corrections |
|---|---:|---|---:|---:|
| 29126412 / 3 | 396 / 396 | 9 → 11 → 13 | 8 | 4 |
| 29126415 / 0 | 12 / 12 | 5 | 5 | 5 |
| 29126415 / 4 | 125 / 125 | 9 → 9 | 9 | 9 |
| 29126416 / 2 | 94 / 94 | 10 → 12 | 10 | 7 |
| 29126417 / 0 | 687 / 686 | 7 → 7 → 5 → 5 | 0 | 2 |

Both arms share the error counts. Single corrections alone cannot
reach truth on any block. Only 29126417 allows an improving
correction sequence at radius two, with a minimum of four moves.
Of eight strictly improving first edits there, only ranks 2, 3, 4
and 8 admit a continuing strict path using only corrections.

[Barrier calculation](barrier604co.py) works backwards over every
remaining-error subset. Minimize the largest edit over strictly
improving paths. Separately minimize the largest single score drop
over correction paths limited to two bits per step. In table order
the minimum drops are 0.003144893, 0.014281584, 0.005489880,
0.002839057 and zero. These bounds do not cover detours that
introduce new errors or alternative starts. In particular a
different search could still reach the same word. The other
wrong block on 29126415 remains a ranking failure as well.

## Reproduce

Use [604cn scratch](parent604cn-results.md#reproduce). Require
exact counts, strict steps and drops within 1e−8.

~~~sh
P=tests/wid0_integrity
python3 -B "$P/moves604co.py" "$D"
python3 -B "$P/barrier604co.py" "$D"
(cd "$P" && python3 -B -m unittest test_moves604co test_parent604cn)
~~~

## Next check 604cp

Sindri, I01 / R03. Test whether keeping the eight best distinct
improving children at each depth preserves a path to truth on
29126417/0. Start once from the diagnostic nearest word and once
from the native leader. Score all one- and two-bit edits of each
retained word, prune non-improvements per parent and keep a global
incumbent. Limit to five depths. Check actual reachability before
and after pruning at each depth. Require exact from both starts
before testing independent controls. If pruning fails, separate
loss of a correction path from absence of improving moves. This
test does not provide a way to select the nearest start.
