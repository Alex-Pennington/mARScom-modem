# 604ai · Native fit selects one correct word but worsens the only fully covered case

December 30 · Sindri · P0 I01 · Preliminary [frozen ranking check](coherent604ah-results.md#next-check-604ai).
**Reject an unconditional override.** On 29126416 the best coherent
entry beats the native winner by 0.000189689 yet has 20 wrong
bits instead of 16. On 29126415 it would repair block 0 but leave
block 4 wrong. The 1 ms control retains the original winner.
No complete payload repair is demonstrated.

The [observer](fit604ai.py) scores all 1,536 coherent entries using
the original two-path fit, timing and measured delay, comparing
against the native expanded winner with the same score then word
tie order. Check the maximum independently before interpreting
truth. Rank is global within the coherent list. Positive margins
favor truth. Errors apply only to the target 40-bit block.

| Seed / block | Evidence | Rank | Truth minus native | Truth minus best other coherent | Native → shadow errors |
|---|---|---:|---:|---:|---|
| 29126416 / 2 | stock | 8 | −0.005247467 | −0.005437156 | 16 → 20 |
| 29126416 / 2 | flat | 7 | −0.005247467 | −0.005437156 | 16 → 20 |
| 29126415 / 0 | stock | 1 | +0.003577640 | +0.003577640 | 23 → 0 |
| 29126415 / 0 | flat | 1 | +0.003577640 | +0.006442479 | 23 → 0 |
| 4804272 at 1 ms / 0 | stock | 2 | −0.001036435 | −0.000770478 | 15 → 15 |
| 4804272 at 1 ms / 0 | flat | 3 | −0.001036435 | −0.000770478 | 15 → 15 |

All three waveform and normalized record comparisons matched. This
is a local analysis of selected failures with known list coverage.
It never substituted the shadow choice. No exact control, latency,
interoperability or promotion claim. Keep the original exclusions,
EOM protections and the [ARM decision](arm604ab-results.md).

Use [604ad setup](shared604ad-results.md) with external scratch.
Require integer equality and absolute margin tolerance 0.000001.
Control2 is the 1 ms variant.

~~~sh
python3 -B tests/wid0_integrity/fit604ai.py "$D"
~~~

## Next check 604aj

At fixed native timing and lag on these same three blocks, compare
the native winner and the best coherent rival by the existing
[held-out prediction score](predictive_panel.py). Keep the candidate
set fixed and separate evaluation from selection. Require the
held-out test to reject the damaging change on 29126416, preserve
the strict correct preference on 29126415 block 0 and avoid a
wrong switch on the 1 ms case. Report the held-out rank of truth
among all coherent entries as a separate diagnostic. No override.
The three missing coherent words in [604ah](coherent604ah-results.md)
still require a different source of evidence.
