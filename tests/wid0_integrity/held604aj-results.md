# 604aj · Held-out scoring endorses the damaging substitution

December 30 · Sindri · P0 I01 / R04 · Preliminary [frozen check](fit604ai-results.md#next-check-604aj).
**Reject the two-score rule.** On 29126416 the same wrong word
beats both native and truth on both scores. A strictly increasing
combination of these two scores cannot put truth ahead of it.
The block would worsen from 16 to 20 errors. No substitution ran
in the receiver. All paired waveforms and normalized outputs matched
the uninstrumented [604ab build](flat604ab-results.md).

The [observer](held604aj.py) keeps the [604ai](fit604ai.py)
native winner and highest-fit coherent entry fixed. Take the latter
in shadow only if it wins the native comparison and improves
[held-out prediction](override_trace.py) strictly. As in
[predictive_panel](predictive_panel.py), predict each symbol from
guarded neighbors at center timing. These are held-out observations
within selected failures, not independent waveforms.

| Seed / block | Fit rival − native | Prediction rival − native | Prediction truth − native | Truth prediction rank stock / flat | Errors native → gated | Errors prediction alone |
|---|---:|---:|---:|---|---|---:|
| 29126416 / 2 | +0.000189689 | +0.006574898 | +0.002899702 | 303 / 296 | 16 → 20 | 19 |
| 29126415 / 0 | +0.003577640 | +0.034753216 | +0.034753216 | 1 / 1 | 23 → 0 | 0 |
| 4804272 at 1 ms / 0 | −0.000265957 | +0.002368772 | +0.022889888 | 1 / 1 | 15 → 15 | 0 |

Ranks and prediction-only winners use the full 1,536 coherent
entries per arm. On 29126415 block 4 still lacks truth. On the
1 ms variant the fit rival has 18 errors and loses to native fit.
Prediction alone finds truth there, but worsens 29126416. Reject
that alternative too. No end-to-end gain or ARM candidate.

After [604ad setup](shared604ad-results.md) use an empty external
directory. Require the table exactly within 0.000001 for margins.

~~~sh
python3 -B tests/wid0_integrity/held604aj.py "$D"
(cd tests/wid0_integrity && python3 -B -m unittest test_held604aj)
~~~

## Next check 604ak

Hold the selected words and all fits fixed. Decompose the original
prediction difference into four consecutive ten-symbol contributions
on these three blocks. Test whether omitting one quarter reverses
the damaging preference on 29126416 while every omission preserves
the valid preference on 29126415. Check the same contrasts for
truth versus native and against the 1 ms control. Require the four
terms to reconstruct the original score difference. Do not refit
or replace the receiver output.
