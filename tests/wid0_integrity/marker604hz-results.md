# 604hz · Three damaged markers and one early stop

December 30 · Sindri · P0 I02 / I03 / I20 · preliminary.

**The last payload word also carried corrupted marker bits in
all three weak misses.** The [#104 report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/104#issuecomment-8236177549)
left this question open. The [observer](marker604hz.py) checked
[the four specified misses](stages604hy-results.md#next-check-604hz)
and four opposite-SNR pairs locally. Each matched the plain workload
on waveform hash, both normalized returns and votes under the
[604hy checks](stages604hy-results.md#reproduction). Controls at
+8 dB for 17, 37, 45 and −5 dB for 13 were exact on both arms.
These are selected synthetic observations without independent
native receipt verification.

| Seed / dB | Released payload bits | Payload errors stock → joint | Marker bits released | Marker errors | Stop |
|---|---:|---:|---:|---:|---|
| 40126417 / −5 | 392/392 | 17 → 17 | 32 | 4 | Input exhausted |
| 40126437 / −5 | 168/168 | 4 → 4 | 32 | 12 | Input exhausted |
| 40126445 / −5 | 104/104 | 12 → 12 | 32 | 7 | Input exhausted |
| 40126413 / +8 | 200/368 | 22 → 0 | 0 | Unobserved | Weak disagreement |

Payload and marker errors exclude fill. Scan every bit for the
first exact 0x4B65A5B2, as in [the receiver](../../third_party/m110-modem/src/m110d/appd_walsh.h).
Correcting only released payload bits would restore **zero**
endpoints. Restoring the complete mixed word from known truth
would give the expected first marker and exact payload for all
three weak misses. This is a diagnostic upper bound. No receiver
was given truth, and no fragments were promoted.

## Different failure mechanisms

- **17 / word 9** carried 32 payload and eight marker bits. First
  pass and refinement were both exact. Delay −20 recovery had
  truth among its top eight but overwrote it with 21 errors.
  The next 24 marker bits were intact. Both arms shared the damage.
- **37 / word 4** carried eight payload and all 32 marker bits.
  Errors fell from 21 to 16 on refinement. With measured delay
  zero, 1,117 of 1,536 paired rescorings agreed on truth. Among 33
  distinct proposals truth ranked 1, 1, 3, 3. Both phase winners
  had 28 errors. Preserve the split-vote veto.
- **45 / word 2** carried 24 payload and 16 marker bits. Errors
  were 22 then 26 then 19 at delay +10. Nearest ranked and top
  eight distances were 11 and 14. Ranking alone cannot repair it.
  The next 16 marker bits were intact.
- **13 / word 2** began exact, lost 22 bits on refinement and
  regained all 22 on a singleton. At word 5 the weak block
  (quality 0.18151) had 20 and 24 first and refined errors.
  Disagreement stopped both receivers with no pending word.
  The marker would start in word 9. Keep this changed incomplete
  return as a veto. The matched weaker signal delivered exactly.

## Reproduce

From tests/wid0_integrity use the [604hy environment](stages604hy-results.md#reproduction).

~~~sh
python3 -B -m unittest test_marker604hz test_stages604hy
python3 -B marker604hz.py
~~~

## Next check 604ia

Sindri · P0 I01 / I02 / R04. Can full first-pass and refinement
agreement distinguish a harmful nonzero-delay overwrite from
necessary recovery? Test unchanged word equality on stored 604hy
and 604hz observations and the separate [604ar](repair604ar-results.md)
and [604at](hold604at-results.md) stock payload summaries. Equal
error counts alone cannot prove equal words. For separate controls
freeze one previously unlisted #39 primary per architecture, −5
and −3 dB, EEE and WWW, requiring a changed stock recovery.
Exclude numeric seeds in tracked WID 0 studies at a353baa,
order by SHA-256 of 604ia- followed by the decimal seed, take
the smallest in each cell and record empty cells. Require archived
pair parity and include marker changes. Reject the discriminator on
any lost exact, new wrong, changed wrong or changed incomplete
return. Require an independent useful correction before any
receiver trial. No endpoint relaxation or tuning.

## Verification follow-up

The stage trace comes from the trial arm. Its pre-vote recovery
words must reconstruct the separate stock return. The two scans
use the same offset and bit order. An unreleased weak word falls
outside the released block count. A source review and local check
identified several printed diagnostics without assertions. The
grader now rejects drift in marker counts, mixed-word bounds,
stage errors, recovery distances, split votes, singleton and weak
stop. All eight retained observations passed with unchanged output.
Delay −1 on the older trace alone is ambiguous without the recovery
predicate. [604ib](access604ib-results.md) logs actual recovery
calls, including whether a neighbor beat the original list leader.
