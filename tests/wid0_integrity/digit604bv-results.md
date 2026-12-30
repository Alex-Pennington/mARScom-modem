# 604bv · Four-way coherent scoring isolates one recoverable word

December 30 · Sindri · P0 I01 / R03 · Preliminary
[projection check](sparse604bu-results.md#next-check-604bv).
**Keep 29126416 for a control challenge.** With recorded first
labels, the coherent digit winner is exact on this one weak word
on both arms. The corresponding bit winners have 28 and 20 errors.
On each of the other four weak words a valid rival outscores truth
even before bit projection. Projecting to bits cannot be the sole
cause there. No receiver change, delivered gain or independent trial.

[The comparison](digit604bv.py) holds labels, mask and gain window
fixed. Compute four correlations per symbol against the weighted
neighbor estimate. Check the projected metrics against 604ao and
the global bit winner independently. Sum the original four-way
scores at each valid word's encoded digits on the same 24-per-state
list. Counts below show bit errors before → after and numbers of
entries strictly ahead of truth by digit score. Compare truth even
when absent, without inserting it into selection.

| −3 dB seed / block | Stock | Ahead | Flat | Ahead |
|---|---:|---:|---:|---:|
| 29126412 / 3 | 19 → 16 | 81 | 19 → 22 | 73 |
| 29126415 / 0 | 24 → 24 | 16 | 16 → 17 | 10 |
| 29126415 / 4 | 20 → 18 | 717 | 18 → 26 | 886 |
| 29126416 / 2 | 28 → 0 | 0 | 20 → 0 | 0 |
| 29126417 / 0 | 18 → 24 | 328 | 14 → 24 | 228 |

On 29126412 both bit winners lose the direct comparison against
truth, but other rivals still beat it. On 29126416 the bit winners
trail truth by 2.471910% and 9.076287% of summed per-symbol score
ranges. Both arms retain all five matched +8 dB controls exactly.
A list win cannot establish the maximum over all possible words.

## Diagnostic with fully correct training

| −3 dB seed / block | Stock | Ahead | Flat | Ahead |
|---|---:|---:|---:|---:|
| 29126412 / 3 | 23 → 25 | 4 | 23 → 24 | 8 |
| 29126415 / 0 | 0 → 0 | 0 | 24 → 0 | 0 |
| 29126415 / 4 | 19 → 23 | 16 | 18 → 21 | 33 |
| 29126416 / 2 | 20 → 0 | 0 | 20 → 0 | 0 |
| 29126417 / 0 | 17 → 0 | 0 | 18 → 0 | 0 |

Truth is absent on 29126412, present on 29126415 block 4 and
outranked on both. Keep these failures separate from the
29126417 label-dependent omission. Only the offline grader uses
reference training. The two arms share the same signals.

Use the [604ao inputs](labels604ao-results.md). Require the exact
tables and normalized percentages within 0.00001 percentage point.
Output gives seed, block, arm (0 stock), dB, labels, bit and digit
errors, membership, number ahead and the two margins over truth.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/wid0_integrity/digit604bv.py "$LABELS604AO"
~~~

## Next check 604bw

Sindri, I01 / I04 / R03. Freeze the 604bv original first-label,
native-mask, 24-per-state digit winner. Compare bitwise to final
stock on the six [604ax](source604ax-results.md) blocks and 22
[604bq](fresh604bq-results.md) words. Reject on any lost exact word
or newly damaged bit. Count repairs, added errors and shared wrong
bits separately. If exact controls survive, extend to the 604ar
repair challenge before considering receiver integration.
