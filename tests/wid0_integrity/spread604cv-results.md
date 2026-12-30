# 604cv · Spreading starts across the list misses every feasible route

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject this selection rule.** Per arm, neither native order nor
maximum minimum distance covers a feasible path on any of the five
earlier wrong blocks or the one fresh block. Four of those six blocks
have a feasible path somewhere in the list. Two have none. On the
fresh failure, the nearest selected word moved from 11 errors to 12.

[Plan](reach604cu-results.md#next-check-604cv) ·
[selector and cached comparison](spread604cv.py). Begin at the native
leader and repeatedly take the word farthest from its nearest selected
word, breaking ties by first occurrence. Keep 64 distinct starts.
Compare with the first 64 native positions. Only after selection use
reference bits to measure distance and check exact reachability in up
to five strictly improving one- or two-bit edits, without pruning.

| Seed / block | Feasible starts anywhere per arm | Native min errors | Spread min errors native / flat |
|---|---:|---:|---:|
| 29126417 / 0 | 4 | 14 | 11 / 11 |
| 29126412 / 3 | 1 | 12 | 10 / 10 |
| 29126415 / 0 | 0 | 5 | 8 / 8 |
| 29126415 / 4 | 1 | 13 | 9 / 11 |
| 29126416 / 2 | 0 | 11 | 12 / 12 |
| 32126442 / 1, fresh | 5 | 11 | 12 / 12 |

On 29126412/3 the spread rule reaches ten errors, but the remaining
edits cannot all improve the score. Two old blocks share one signal.
The fresh signal was already identified as a failure before this
diagnostic. These are conditional findings on synthetic inputs.
No new delivery, integrity rate, CPU saving or production change.

## Reproduce

Reuse the [604cq](bound604cq-results.md#reproduce) and
[604cu](reach604cu-results.md#reproduce) scratch directories as
OLD and FRESH. They may be identical. No new waveform runs required
when the arrays are available.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/spread604cv.py" "$OLD" "$FRESH"
(cd "$P" && python3 -B -m unittest test_spread604cv test_bound604cq)
~~~

## Next check 604cw

Sindri, I01 / R03. Change the source of proposed words. Use the
[604ao](labels604ao-results.md) correlations on the five old blocks
and matched +8 dB controls. Compare width 24 per trellis state from
the original labels against a second list regenerated from the
refined labels with the same finger mask. Rank each by its own soft
metric, with descending packed word for ties. Check both arms.
Unlike [604cr](ordering604cr-results.md), regenerate proposals before
scoring. Count new distinct words within ten flips among the first
64 and losses of exact control coverage. Advance to exact path checks
only if the revised top 64 contains a new eligible word absent from
the entire original list on both 29126412/3 and 29126417/0 in both
arms with no exact control losses. Distance alone is insufficient.
Keep 32126442 separate until the old check passes.
