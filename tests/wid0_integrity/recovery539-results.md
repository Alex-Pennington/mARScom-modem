# WID 0 SHORT · Candidate omission, bypass and local gain training

**December 24, 2026. Keep factor 2 and native recovery.** The 53-error delivery on 5350501 combined two distinct failures. Both transmitted words win under the existing residual score when admitted. Two fresh draws on the original fade improved. Four independent dual fades produced zero gains. Close the eight-pair check. All follow-up tests below are diagnostic.

## Which stage lost the words?

Start at [eaf422c](noise538-results.md). [Freeze](freeze539.py) recovers both projected replacements using pair535 with the replay callback suppressed, before checking labels. The exact historical lists had 8,069 and 3,256 distinct words. The two picks won every required comparison with minimum leads 3.220 and 42.051 per thousand. Both subsequently matched the reference.

[Shadow search](shadow539.py) runs the original first-pass and expanded trellis lists, restores refinement on the bypassed block, and scores the frozen projections separately. The logged grids, block 4 bank prefix, input digest and decoder fields agreed, with the extra search counters accounted for. Direct least squares checked the C++ scores of leading and selected words. Blocks are zero-based.

| 5350501 | Block 4 | Block 5 |
| --- | ---: | ---: |
| Quality, alternate flag | 0.266765, yes | 0.321058, yes |
| First / refined / final bit errors | 25 / 17 / 27 | 18 / 26 / 26 |
| Native search | Ran | Bypassed above 0.32 |
| Minimum distance from 1,537 initial entries including refinement | 7 | 0 in shadow |
| Minimum distance from eight parents | 16 | 0 in shadow |
| Minimum distance after adding refined paths, before edits | 4 | 0 in shadow |
| Existing score rank on frozen list | 1 | 1 |
| Lead over list runner-up per thousand | 4.962 | 43.331 |

The two-bit neighborhood could never reach block 4 truth. Even the expanded list's eight parents were at least 16 bits away. Injecting the projected replacement improved the score over the native winner by 9.278 per thousand. Block 5 already had the correct first-ranked parent in the bypassed search. That search alone would leave 27 earlier errors.

[Counterfactual waveform audit](evidence539.py) compared each transmitted word to the final native choice. Positive values favor truth. Each row divides the residual energy difference by the observed cropped center energy and multiplies by 1,000. The full matched-filter output has twice the sampling density of the cropped grid, so the magnitude change includes decimation. Compare signs across rows.

| Scoring condition | B4 | B5 |
| --- | ---: | ---: |
| Exact simulated channel, full filtered complex burst | 167.920 | 381.872 |
| Same, locked interpolated crop | 67.824 | 184.856 |
| Preamble pulse and −9.75 samples, fixed clean truth-trained gains | 61.451 | 181.203 |
| Shared noisy gains, four guarded intervals | 62.217 | 144.810 |
| Candidate-specific noisy gains, four guarded intervals | 50.152 | 147.401 |
| Native score, best timing per word | 9.278 | 69.230 |

Truth beat both earlier passes at each stage too. The exact control 5351501 retained correct refinements at blocks 7–8 behind its zero-lag veto. On 5370503 block 4 the previously selected 21-error rival beat truth at full and cropped support and under the candidate-specific predictor. That word remains outside the permitted repair path. Clean samples, simulator state and labels are diagnostic only.

## Frozen receiver check

[Compact proposal](compact539.py) keeps two survivors per starting state for each of three timings using the native pulse. With just one, the early timing omitted block 4 truth, which ranked second within its start. With two, all timings selected truth on both blocks. Require the same fixed-fit winner, a native score improvement over other passes, and shared and guarded per-word center leads over the 128 center survivors plus pass and additive leaders. Process only one or two adjacent disputed interior full words in an existing delivery with measured lag. Abstain on any failed check. Replay the parser and verify all other bits, counters, length and natural marker. On exposed 5350501 the result was 352 exact bits.

[Eight-pair protocol](pilot539.py) frozen at fe62a509fba3e53b67e1d78ff5637ca2443e1515 before decoding. The four independent duals were selected by proximity of simulated two-block path envelopes to 5350095 blocks 4–5, before waveform generation. Each comparison reused identical input bytes. Conditions were −3 dB referenced to 3000 Hz, 9600 samples/s, 450–2550 Hz edges, 0.5 Hz Doppler, 1 ms equal-power dual paths and paired signs of 75 Hz and 20 ppm. Order 1. No additional trials.

| Payload seed | Channel | Stock → candidate | Observation |
| --- | --- | --- | --- |
| 5390501 | 5390057 | Exact → exact | Boundary veto |
| 5390502 | 5390074 | Missing → missing | Weak stop |
| 5390503 | 5390137 | Exact → exact | Passes agreed |
| 5390504 | 5390110 | Exact → exact | Native veto, 424 bits |
| 5390505 | 5350095 | Wrong → exact | Removed 27 errors in B4 |
| 5390506 | 5350095 | Wrong → exact | Removed 17 errors in B4 |
| 5390507 | 5390257 | Missing → missing | Single fade |
| 5390508 | 5390258 | Missing → missing | Filtered noise |

No exact loss, new wrong, worsened block or null delivery. Independent fades had no eligible edit, so the required fresh gain failed. The two gains used separate noise and payload seeds but the same fading trajectory. Python decision CPU on these two was 0.391 and 0.415 s, excluding subprocess CPU. Whole check including envelope selection, probes and replay used 2.70 s parent plus 22.01 s child CPU and 137,312 KiB peak RSS on this host. These are instrumented analysis costs.

## Post hoc checks

[Attribution](checks539.py) and [alignment](alignment539.py) found unanimous native-template projection of the same 25-error rival on exact 5390504 block 2. The native metric preferred the correct refinement by 9.154 per thousand. The first veto protected this word. Other vetoes could also have intervened. On block 3 the native projections disagreed and omitted truth. With aligned timing, all three projected the same 17-error rival. Preserve the original passes in the competition.

On 5390502 the [diagnostic replay](stop539.py) of the center choice at block 3 reached the natural 240-bit endpoint exactly. The disagreement on preceding block 2 still vetoed release. Increasing the late list from one to 24 survivors per start never admitted truth. Shifting each template by its observation's input-sample offset restored the correct late choice with only two survivors. Shared, quadratic and guarded fits then favored both correct words at all three timings. On ambiguous 5370503 block 4 the aligned lists still lacked truth.

[Fixed-pair decomposition](contrast539.py) held rival, lock and channel fixed. On 5390504 block 2 the correct center word led by 23.403 per thousand on clean samples with 96 grid samples per gain fit (20 ms). Signal-noise interaction cost 4.770 and the pure noise fit cost 9.480. With one constant fit over the block, the clean lead reversed to −3.486. At 96 and 192 samples truth won on 16/16 fresh additive draws each, at 1,248 on 12/16 and at 2,496 on 3/16. Four comparison pairs on 5350501 B4–5 and 5390505/06 B4 won all 16 at every tested length. These fixed-word contrasts reuse selected draws for rival choice. They measure score sensitivity only.

## Held-out local prediction

[Guarded comparisons](guarded539.py) omitted one 64-sample Walsh interval and the receiver guard on each side. Fit one complex gain per path from up to R intervals on each side. For the same 25-error rival on 5390504 B2 the observed lead was +12.736, +13.909 and +11.189 per thousand at R = 2, 3 and 5. Whole-block constant and quadratic predictors gave −10.650 and −12.561. The clean quadratic score was positive, so the constant model's clean error alone cannot explain the quadratic reversal.

[Full compact lists](union539.py) included all original passes and the two-survivor projections at early, center and late timings with native and phase-aligned preamble templates. Use native and preamble center predictions separately. Check each rival after subtracting its most favorable single interval for the winning word. This deletion measures concentration of score contributions without retraining. With two neighbors per side, false winners appeared on 5390504 B3 and 5350501 B4. Three and five agreed with truth under both templates on all nine exposed words containing truth and retained the lead under deletion. They disagreed on 5370503 B4 where truth was missing. The repeated timings share data.

[Separate archived challenge](challenge539.py) frozen at 1e7403aa1a5c95f2a6681cdc0cc7b7e427ad2d5f. A word required one unique common winner under both templates at both radii, beating all rivals after the deletion check. Of 16 other complete disputed words across ten previously studied bursts, 13 passed, all correct. Three changed a wrong final word to truth at the word level, on 5300401 B1, 5350502 B1 and 5370505 B2. Ten retained a correct word. Disagreement prevented a decision on 5310204 B3, 5370504 B9 and 5370506 B3. Truth was present in all 16 lists. This tests recognition among available candidates. It leaves absence risk and generalization to unseen fades unresolved. Do not infer 13 deliveries or a population rate.

[Suffix replay](suffix539.py) confirmed 5370505 B1 refinement and corrected 15 errors on B2. The burst still stopped after two committed blocks. [Branch instrumentation](pending539.py) verified byte-identical output and all three existing grids. B2 quality 0.215703 put 40 corrected bits into pending state. B3 quality 0.232213437641 with alternate flag set triggered the second-weak-block break before the next candidate grid. Keep the missing outcome.

## Decision and next action

Retain the native veto, full-word and suffix checks, natural EOM, zero-lag protection and default factor 2. Keep 535–539 pilots closed. The radius consensus merits a separate test of candidate absence. Next instrument the B3 stop on 5370505 with an observation-only copy of the block computation. Capture first and refined proposals and the locked grid without committing pending data. Confirm identical digest, existing grids and stock output before using it. Freeze the 3/5 interval rule, include all native passes and aligned lists, and compare the withheld B3 to 5370503 B4 and the three abstentions. Check whether any wrong or truth-absent list passes all four predictions. If so, reject the rule as a standalone release test. If it survives, challenge the fixed rule first on disjoint simulated noise with the grid lock held fixed, rebuilding lists from observations. Keep all labels, clean signals and generator settings out of receiver decisions. No parser weakening. Only a subsequent separately frozen end-to-end check can establish delivery gains.

## Reproduction

Use the [538 setup](noise538-results.md), including private 535–537 traces, probe530, suffix532, agree526 and lag531 headers, and the original pinned modem cfe6fb9130ac96556e3358390fef26f396f9be6f. CPU AMD EPYC 9V74, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, g++ 14.2, C++17 -O2 -static -ffp-contract=off -pthread -DM110D_WALSH_FING_THR=2.0. Use a private working directory, PYTHONPATH set to the absolute tests/wid0_integrity path. Reuse validated completed stages. No fresh run required for existing evidence. Keep all generated lists, data, traces and logs private.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
for step in freeze shadow evidence compact pilot checks stop alignment contrast guarded union challenge suffix pending
do
    python3 "$PYTHONPATH/${step}539.py" > "${step}539.private"
done
```

Pilot payload IDs 5390501–08. Noise seeds 5390601–07 and null 5390258. Fixed-pair noise draws were 16 consecutive innovations starting at each of 5391001, 5391021, 5391041, 5391061 and 5391081. All pilot audio digests rechecked. Shadow probe SHA-256 45388f5fddf7a36f199e52d85e716197a2377d4b6f49bc8c705e0dd8aa3c893c.

## Sindri evidence

[PR 37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) and [issue 39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) still report ARM64 1797937986617265974-5b62a1cffd6c and x86 1797937986260701216-dab1de69df6b. Controller figures are 709 accepted per target, 59/144 bridge differences including 32 outcome disagreements, CPU 18.30/7.15 h, wall 28/54 min, peak RSS 27.4/22.6 MiB. Published weak dual cells sum to 10,368 + 10,352 primary pairs, 62 + 46 gains, one ARM64 exact loss to wrong, with 0/192 null deliveries in separate controls. L fails. No private exports available to check receipts with pool_gate.py. [Issue 34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34) reports 25 accepted per target. Prioritize export verification on receipt.
