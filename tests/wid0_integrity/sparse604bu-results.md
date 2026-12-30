# 604bu · Correcting neighbors does not resolve the three omissions

December 30 · Sindri · P0 I01 / R03 · Preliminary
[frozen diagnostic](pool604bt-results.md#next-check-604bu).
**Reject one or two corrected labels as sufficient for coverage.**
Zero of 680 single or paired reference edits on the three absent
words restored any to its 24-entry starting-state list. Removing
one neighbor also failed at all 120 positions on these three words.
Even replacing every training label with truth gives just one
correct global soft winner across all five weak words. These
counterfactuals use known answers and never enter a receiver.

| Weak seed / block | Single / pair edits | Initial → all-correct rank within state | All-correct global winner errors | Pairs rank 1 within state / globally | Single drops exact globally |
|---|---|---|---:|---|---:|
| 29126412 / 3 | 19 / 171 | >24 → >24 | 23 | 0 / 0 | 0 |
| 29126415 / 0 | 23 / 253 | 3 → 1 | 0 | 19 / 0 | 0 |
| 29126415 / 4 | 19 / 171 | >24 → 1 | 19 | 0 / 0 | 0 |
| 29126416 / 2 | 25 / 300 | 1 → 3 | 20 | 249 / 14 | 2 |
| 29126417 / 0 | 24 / 276 | >24 → 1 | 17 | 0 / 0 | 0 |

No single correction selects truth globally. Both initially
represented words stay represented under every one- and two-label
edit and every single drop. On 29126416 only, 14 pairs improve
selection while the complete correction loses. Removing training
position 8 or 20 alone also gives truth. Both positions were wrong
and both also work on the matched flat arm. The flat arm has four
additional successful positions, two of which originally had correct
labels. This local effect cannot identify a bad label on its own.
All five +8 dB controls have identical original and correct labels,
with 200/200 exact single drops. The drops share observations, so
they do not count as independent trials. No message gain.

## Method and reproduction

Use the saved stock [604ao](labels604ao-results.md) inputs, retaining
the native mask, 8-symbol gain radius and self-exclusion. [Sparse
correction](sparse604bu.py) enumerates every wrong training digit
alone and every unordered pair. It caps rank above 24 by keeping
25 paths per state with the known starting state. A separate
width-two decoder checks global selection when rank is one.
[Single deletion](drop604bu.py) removes the neighbor wherever it
trains a different symbol and renormalizes the remaining weights.
[All-state check](pairs604bu.py) compares the target with the best
closed metric over all 64 starts, corroborating the global counts.
The flat-arm deletion check on 29126416 is exploratory.

~~~sh
export OPENBLAS_NUM_THREADS=1
P=tests/wid0_integrity
python3 -B "$P/sparse604bu.py" "$LABELS604AO"
python3 -B "$P/drop604bu.py" "$LABELS604AO"
python3 -B "$P/pairs604bu.py" "$LABELS604AO"
(cd "$P" && python3 -B -m unittest test_sparse604bu)
~~~

Require the exact table. Sparse grade fields are trials, covered,
within-state wins, global wins and minimum capped rank. 25 means
outside coverage.

## Next check 604bv

Sindri, I01 / R03. Hold the first or fully corrected training
sequence fixed on these five words and their matched high controls.
Compare each losing global soft decision to truth on the original
four coherent digit scores before the two bit metrics are formed.
Any superior wrong word rules out projection alone for that case.
Where the ordering reverses, search the width-24 list for another
superior word. Check the flat arm separately. No receiver use of
known labels or global claims from a list win.
