# 604ap · Pooling fingers finds one correct global winner but loses list coverage

December 30 · Sindri · P0 I01 / R04 · Preliminary [frozen check](labels604ao-results.md#next-check-604ap).
**Reject replacing the native mask throughout.** Using all fingers
active at least once in a word restores one missing entry on
29126412, but the global winner still has 21 errors. It drops
29126415 block 0 from the list. On 29126416 alone the correct
word wins globally on both arms without reference labels.

| Seed / block | Active slots → union | Native rank | Union rank | Union with true labels |
|---|---:|---:|---:|---:|
| 29126412 / 3 | 44 → 80 | 203 / 188 | 1 / 1 | 1 / 1 |
| 29126415 / 0 | 70 → 280 | 3 / 2 | 221 / 51 | 1 / 1 |
| 29126415 / 4 | 61 → 80 | 304 / 800 | 50 / 89 | 1 / 1 |
| 29126416 / 2 | 64 → 120 | 1 / 1 | 1 / 1 | 1 / 1 |
| 29126417 / 0 | 54 → 120 | 13,506 / 5,184 | 14,233 / 3,294 | 4 / 4 |

[Coverage](union604ap.py) checks the saved native scores and both
604ao ranks before changing only the mask. Slots count symbol and
finger combinations out of 600. Ranks are stock / flat within
the known start state. Reference training restores coverage on
all five but cannot be used by the receiver.

| Seed / block | Native refined errors | Union errors | Union with true labels |
|---|---:|---:|---:|
| 29126412 / 3 | 19 / 19 | 21 / 21 | 27 / 27 |
| 29126415 / 0 | 24 / 16 | 21 / 9 | 0 / 0 |
| 29126415 / 4 | 20 / 18 | 15 / 23 | 15 / 16 |
| 29126416 / 2 | 28 / 20 | 0 / 0 | 0 / 0 |
| 29126417 / 0 | 18 / 14 | 19 / 21 | 10 / 10 |

The additional [global check](best604ap.py) takes the two highest
scoring closed paths per state, checks the leader is unique and
compares across all 64 states. Native errors reproduce the
[604ad refinement](shared604ad-results.md). Every +8 dB counterpart
ranks first and decodes exactly under all four conditions. The
global check precedes recovery, which left 16 errors on 29126416.
It gives no evidence of a changed delivery.

After [604ao setup](labels604ao-results.md), use the same external
directory. Require exact ranks, errors and score parity.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/wid0_integrity/union604ap.py "$D"
python3 -B tests/wid0_integrity/best604ap.py "$D"
(cd tests/wid0_integrity && python3 -B -m unittest test_union604ap)
~~~

## Next check 604aq

On these saved observations, compare the union winner trained by
first-pass labels against one trained by the native refined winner.
Unlike [603af](restrict603af-results.md), examine only the five
damaged words that entered recovery, with matched high controls.
Would strict agreement identify the exact 29126416 word while
abstaining on every still-wrong proposal on each arm? Reject on
any wrong agreement or failure to recognize the target. No decoder
substitution. Require disjoint repair controls before any candidate.
