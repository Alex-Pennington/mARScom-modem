# 604fr · The correct word is available but loses the vote

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary list diagnostic

[Plan](timing604fq-results.md#next-check-604fr) · [Probe](options604fr.py)
· [Tests](test_options604fr.py) · [Original words](toggle604fp-results.md)

**On 4909562 both lists contain the exact word 2. Neither would
select it by frequency.** With ordinary phase compensation, 245
training paths yield the truth while 603 yield the most common
wrong word. With compensation removed, the counts are 248 versus
552. The 604fp single-selection grid had no exact option here.
Prioritize the ranking problem. Keep the receiver unchanged.

## Paired evidence

For each of the four 604fp holdouts use only the stock observation.
Keep the 40-symbol selection mask fixed. Visit the 24 best closed
first-pass paths per initial trellis state. For each path use its
bits as training for the unchanged second-pass calculation, once
per correlation frame. Native uses the tracked intersymbol phase
rotation. Flat uses the same per-symbol array before that rotation.
Within-symbol carrier compensation remains in both. The reference
never enters proposal generation.

| Seed | Stock errors first → refined | Nearest training errors | Native exact / most frequent | Flat exact / most frequent | Both exact on same training | Distinct native / flat words |
|---|---:|---:|---:|---:|---:|---:|
| 4800329 | 14 → 23 | 10 | 553 / 553 | 731 / 731 | 535 | 126 / 139 |
| 4909562 | 22 → 24 | 8 | 245 / 603 | 248 / 552 | 216 | 125 / 122 |
| 4806492 | 0 → 0 | 0 | 1,536 / 1,536 | 1,536 / 1,536 | 1,536 | 1 / 1 |
| 4904729 | 0 → 0 | 0 | 1,536 / 1,536 | 1,536 / 1,536 | 1,536 | 1 / 1 |

Each frequency column shows two counts out of 1,536. Maximum
frequency does not establish a unique leader. On 4909562 the two
frames have 29 native-only and 32 flat-only successes on top of
216 shared. Their union contains 277 successful training labels.
The stock first-pass word itself is absent from these 1,536
closed training candidates. Its separate self check reproduces
24 wrong bits under both frames. On 4800329 stock training
reproduces 23 wrong bits with native compensation and an exact
word with flat correlations. These are same-input comparisons.
The largest wrong counts in the two frames could refer to
different outputs. Measure agreement by exact word identity.

## Decision and limits

Training diversity satisfies the narrow coverage test on both
wrong words and retains the two exact controls. Reject choosing
by simple frequency as a solution for both failures. All 1,536
labels per case are strongly dependent, so no binomial confidence
interval across labels is meaningful. The four inputs are selected
by stock outcomes and were already examined in 604fp. Only word 2
was studied. No alternative entered the receiver, no measured
delivery gain, no ARM submission and no production change.

## Reproduction

From tests/wid0_integrity with the [604fm dependencies](anchor604fm-results.md#reproduce)
run the following. The optional arguments in [604fp](toggle604fp-results.md#reproduction-and-limits)
verify the same roster and archive outcomes.

~~~sh
python3 -B -m unittest test_options604fr
python3 -B options604fr.py
~~~

The probe requires 1,536 unique training words with 24 per state,
matches the stock first-pass decoder and native rescore, reconstructs
the returned bytes and checks the same-label results when the first
word appears in the training list. All four stock archive comparisons
matched. One local x86_64 host with both draw orders.

## Next check 604fs

Sindri · P0 I01 / R03. For each exact 40-bit output count the
training labels for which native and flat give that same output.
Rank by this count alone, treating ties as unresolved. Test whether
truth uniquely leads on 4909562 and 4800329 and on both exact
controls. Verify all marginal totals above and the original bytes.
Report overlap of the leading wrong words and the truth rank even
on failure. If coverage survives but selection fails, compare the
truth and highest common rival on observations excluded from gain
training. Require separate disjoint cases before interpreting any
ranking result as generalizable. No output or threshold change.
