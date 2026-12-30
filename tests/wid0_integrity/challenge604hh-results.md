# 604hh · A five-bit error survives more paired edits than the correct word

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](recur604hg-results.md#next-check-604hh) · [Analysis](challenge604hh.py)
· [Tests](test_challenge604hh.py)

**Reject paired recurrence as an integrity check.** The first
remaining wrong word on each signal is a counterexample. On
4800326 the five-bit error recurs jointly on 22 edits versus
6 for the correct word at its own [first shared source](recur604hg-results.md).
No minimum count preserves that correct example while excluding
this error. The first sources differ, so the two counts are
conditional on different starting words.

| Signal | Source index | Wrong bits | Shared votes | Initial path gaps native / flat | Recurs native / flat | Paired |
|---|---:|---:|---:|---|---|---:|
| 4800326 | 1 | 5 | 146 | +315.112 / +279.708 | 26 / 23 | 22 |
| 4903911 | 4 | 13 | 265 | +54.432 / +97.749 | 6 / 12 | 5 |

Change one bit of the training word, numbered from zero at
the least significant bit. With both views fixed, compare
the entire original output word to the best other path.
On 4800326 edit 1 gives margins +48.192 and +250.972.
On 4903911 edit 31 gives +65.410 and +62.463. No ties within
1e−8. The best smaller gaps across edits are +335.848 and
+70.700. On both signals these wrong words are more stable
than the selected 22-bit error on 4903911.

The search excluded the shared words tested in 604hg,
deduplicated by full identity in source order and stopped
at one witness per input. Only 1 of 26 and 1 of 41 remaining
words were needed. No prevalence estimate, payload change
or performance gain follows.

## Reproduction

Use [604hd setup](spectral604hd-results.md#reproduction).
The checks reused stored observations. Require counts and
indices exactly and displayed gaps within 0.001. All 19
targeted checks passed.

~~~sh
python3 -B -m unittest test_challenge604hh test_recur604hg test_expand604hf test_training604he test_margin604go test_teacher604gd test_spectral604hd
python3 -B challenge604hh.py
~~~

## Next check 604hi

Sindri · P0 I01 / R03. Check dependence on source selection
without changing words. For 4800326 use the correct word and
the index 1 error, for 4903911 the index 4 error and for both
exact controls the correct word. Order the original matching
indices and test zero-based ranks floor(k N / 4) for k = 1, 2, 3.
Use all 40 paired edits, excluding previously tested first
sources. Require strict separation of correct and wrong paired
counts at each rank and across ranks. Report actual indices,
ties and overlap. Keep these conditional diagnostics distinct
from independent signals.
