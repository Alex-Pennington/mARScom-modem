# WID 0 SHORT · One fresh payload repair and a faster candidate search

December 24, 2026. **Keep stock factor 2.** The three-word check recovered eight bits on one independently generated burst and preserved an unrelated correct recovery in the same burst. The fourth word added cost without changing the accepted results. Continue with three candidates in research. One discordant pair in a channel-selected check gives a two-sided exact sign p of 1.0 and cannot establish a population gain. Marker restoration stays disabled.

## What changed in the instrument

Starting from [68a546f](https://github.com/Alex-Pennington/mARScom-modem/commit/68a546f7391a1073f1468570b3b99fcbcdbcc94c), [native531.py](native531.py) reuses the factor-2 first-pass ranking and the original local search. When recovery changes the refined word, it adds unique closed paths from refined observations at width 24 per state. It keeps the best unedited parent by segment fit, the refined word and stock recovery. A fourth-word comparison adds the expanded local-search winner. It requires a common winner by more than 1e-10 at all three timings using the existing leave-one-Walsh-interval-out predictor. Stock remains the fallback.

The native preamble model fits a common timing for each accepted frame and one gain per path on training samples. It compares the single path with nine two-path spacings within one sample of measured delay at quarter-sample steps. Require positive held-out gains in all four quarters. Primary spacing minimizes summed held-out error, so the quarters share information. Compare separately against spacing selected on the training complement for each fold. Both start at the full-preamble estimate.

[check531.py](check531.py) verifies the stock output, audio digest and native proposals against the Python implementation. It checks all candidate scores with independent least-squares solves on the same samples, using the same native template bank. Only complete 40-bit blocks in a delivered WID 0 SHORT payload qualify. Replay edited words through the original parser on identical audio. Require the original acquisition, WID, EOM index, block count and every byte outside the edit. Read payload labels after these checks. The probe emits proposals while decoding stock. Final admission and replay are still external. No production code changed.

## Paired evidence

[The first challenge](screen531.py) froze at 84166837d910c768856e7a3f082363611865ef27 before waveform decoding. The simulator selected eight disjoint fades from 192 channel envelopes using only nominal duration and path magnitudes. It matched block 2 of channel 5301117 at target RMS 0.40 or 0.46, with preamble, neighboring and tail strength constraints. Separate single and filtered-noise controls used channels 5310193 and 5310194. No additional draws after seeing results.

| Set | Stock exact / wrong / missing | Three or four, shared spacing | Three or four, fold-specific spacing |
|---|---|---|---|
| 15 exposed eligible bursts | 2 / 13 / 0 | 11 / 4 / 0 | 10 / 5 / 0 |
| Eight fresh duals | 4 / 1 / 3 | 5 / 0 / 3 | 5 / 0 / 3 |
| One fresh single | 0 / 0 / 1 | 0 / 0 / 1 | 0 / 0 / 1 |
| One fresh null | No delivery | No delivery | No delivery |

All nine fresh signals acquired and identified. The null acquired but failed WID. Stock delivered 1,864 payload bits, eight wrong. The guarded replay delivered the same bits with zero errors. No exact losses, newly wrong deliveries, worsened blocks or null accepts. The single stayed missing, so it supplies no positive preservation evidence. Fresh gains were identical to the longer 530 shortlist. There is no demonstrated accuracy advantage from pruning on fresh inputs.

On 5310205 (channel 5310119, noise 5310305, audio SHA-256 prefix b2c1347518ddc958), delay 2 ms, equal power, 300–2350 Hz, +75 Hz and +20 ppm, the measured lag was −19 samples. Block 4 quality was 0.25428 with alternate boundary selected. First, refined and recovered errors were 21, 7 and 8. The native list omitted truth. The closest of its eight parents was seven bits away, outside the two-bit search. Adding refined paths put truth first. Its smallest predictive lead over the other two words was 32.47 per thousand of received energy. In block 10, first and stock were exact while refined had 20 errors. Replay changed only block 4 and delivered all 480 bits exactly. The fit winner was already correct, so this does not isolate added value from prediction.

Across 16 exposed blocks, shared spacing admitted 12, repaired nine and retained three correct words. Total errors dropped from 233 to 69. Both variants kept 4806902 exact, protected single 5270602, preserved block 7 and repaired block 8 of 5291603, and reproduced 5301204. Fold-specific spacing lost the 22-bit repair on 4710436 and left 91 errors. The shortlists differed from the full vote on 4700202 and 4710175, where both recovered the correct word, and on two rejected blocks, 4700985 and 5270602. Across all 18 eligible blocks including the fresh pair, the maximum absolute native/Python differences were 5.22e-15 for predictive scores and 3.17e-16 for preamble gains, below 1e-10. All replay assertions passed.

## CPU and memory

The [summary](totals531.py) uses one trace-free measurement per variant per exposed burst, with order rotated by seed. Times are Linux thread CPU and monotonic wall time around receiver execution. Peak RSS is the Linux process high-water mark after exec. Timings exclude diagnostic export, Python and the second parser replay. They include proposal generation on rejected cases. They are local and sensitive to host load.

| Exposed bursts | Median receiver CPU | Median paired added CPU | Median paired added wall | Maximum peak RSS |
|---|---:|---:|---:|---:|
| Stock | 1,527 ms | — | — | 7,580 KiB |
| Three words | 1,658 ms | 138 ms | 136 ms | 7,580 KiB |
| Four words | 1,779 ms | 341 ms | 345 ms | 7,580 KiB |

Three-word median timed additions were 109 ms per burst. Scoring refined paths dominated. The vote itself took 0.68 ms median. The fourth option required another local search taking 322 ms median. No extra gain justified it here.

[gram531.py](gram531.py) caches segment inner products for direct and delayed templates, including cross-symbol overlap and projection on each timing. It checked 27,048 added words across 18 saved grids. Maximum score deviation was 1.11e-16 against direct native rescoring. All highest-ranked parent words matched. Median per-block scoring fell from 79.10 ms to 6.24 ms including setup, a 9.79-fold ratio of aggregate CPU times. Maximum allocated table and index capacity was 410,016 bytes, excluding container overhead.

[fast531.py](fast531.py) integrated the cache for added parents only, rescoring near ties directly. On 4806902, 5291603, 5301204, 5310205 and 5270602 all seven block decisions and parser checks matched. Median time inside preamble, added parent search and vote fell from 114.14 to 39.50 ms per burst. Peak process RSS was 7,700 KiB versus 7,748 KiB previously. This small difference does not establish memory savings. These are component measurements on selected bursts, not deployment cost or cross-architecture validation.

## Why EOM alone is unsafe

[timing531.py](timing531.py) checked 14 isolated pass disagreements with two stable, complete neighbors and a stock or refined EOM. Adjacent fit and prediction chose the same timing in all 14. Fixing the expanded fit winner's 34-bit body and enumerating 64 tail states reached truth on 12. Only the already known 5290102 needed noncentral timing to recover truth. The remaining two bodies excluded truth. On 4710175 both guards passed and timing agreed, yet the selected state still had 18 bad bits. The refined word was exact. On 4700985 block 6 the selected state had 15 errors and both guards failed. Timing agreement cannot authorize marker restoration.

## Rejected weak blocks and the separate pending check

The four undelivered signals all had correct prefixes. Each stopped below quality 0.25 when first and refined decisions disagreed. [stop531.py](stop531.py) reconstructed candidates at those blocks without changing the stop. [pending531.py](pending531.py) then tested one diagnostic change on these exposed failures. Require a measured lag, both preamble checks, the same top parent and expanded fit winner distinct from both passes, positive explained energy in prediction at all timings and unanimous prediction over both passes and eight parents. Leave the candidate pending until a strong next block. Never insert EOM.

- **5310201** stopped at block 1 with quality 0.23364, alternate boundary false and measured delay +10. The two passes were wrong by 21 and 25 bits. The additional search ranked truth first. Its minimum predictive margin was 11.55 per thousand. A causal replay preserving the first 40 bits accepted the pending word, decoded five blocks and found the original marker at 160 bits. All payload bytes matched. This is an exposed repair, separate from the frozen eight-bit gain.
- **5310204** stopped at block 3 with quality 0.21376 and delay +9. Both passes had 22 errors. The 3,073 expanded ranking entries omitted truth. The nearest of eight parents was six bits away. The expanded fit still had six errors. Truth as an oracle would beat the diagnostic vote at all three offsets, by at least 9.99 per thousand. Withhold. The other dual and single had no measured delay.
- [Separate stress check](stress531.py) froze at 6ffcf472aa522737a3b7d309da27717dd4fcc4a0 before testing four new 1 ms, equal-power duals, a single and a null. The screen used 192 new simulated envelopes, anchor channel 5310171 block 1, target RMS 0.46 and 0.42. All five signals acquired and identified. Both stock and pending produced two exact, two wrong and one missing. Noise acquired but failed WID. Single 5311209 stopped with an apparent +18 lag but failed both preamble guards. No pending edit activated. No new wrongs, losses, prefix changes or noise deliveries. The pending check lacks an independent gain. Do not expand this panel.
- The two delivered errors exposed different mechanisms. In a **post-hoc** application of the frozen three-word rule to this second check, 5311204 block 1 improved from 19 errors to exact across all 280 bits. First and refined had 25 and 18 errors. The correct word was absent from the native bank, at least five bits from its top eight, and first after expansion. Count this separately from the first challenge. On 5311203 block 3 the first and refined words had 14 and 22 errors. Quality 0.25463 and alternate boundary both qualified for recovery. The missing delay estimate prevented the search entirely.

[Delay audit](delay531.py) found a −11-sample peak at 0.38676 of the center on 5311203, below the native 0.45 floor. All four training folds and the shared fit selected −10, with held-out improvements of 11.984, 18.760, 15.435 and 8.549 per thousand. In contrast, 5310207's strongest eligible peak was slightly higher at 0.39027 but at −24, and two shared quarters opposed it. The single 5310209 had a 0.30883 peak at −27. Every shared quarter opposed it. Peak height alone cannot separate these examples.

[Counterfactual parser replay](lag531.py) tested both the measured peak and fitted lag on the same 5311203 audio (SHA-256 prefix 3a1d32919f95052e). Forcing −11 or −10 alone left 12 or 18 errors in the native recovery. The native candidate list omitted truth at both. Expanding with refined paths placed truth first at both. The three-word prediction against stock and forced native recovery returned all 256 bits with the original endpoint and unchanged neighboring bytes at both lags. The longer vote repaired −11 but fell back to the original 22 errors at −10. This isolates two causes in one exposed case. It does not establish safety for a lower detection threshold.

## Decision and next experiment

Test missing-delay recovery on delivered, complete WID 0 SHORT blocks with quality in [0.25, 0.32), alternate boundary selected and no native secondary. Use delay531.py to log the strongest eligible subthreshold peak without changing the native floor. Require positive preamble gains in all four shared and training-only folds and agreement on the rounded lag. Compare the measured peak and fitted lag separately. Use fast531.py for the unedited expanded parent and require it to beat stock and the native recovery at all three timings. Compare against the full vote, including the veto at −10 on 5311203. Replay only the proposed block through the original parser. Check 5311203, 5310207, 5310209, 5311209, 4806902 and 5270602 first. Freeze before a small disjoint test with both signs of offset, short and 1 ms duals, single and null controls. Require an activated exact gain without new wrongs, exact losses, worsened blocks, changed neighbors or noise deliveries. Keep pending531.py and marker restoration separate and disabled. Reserve large tests for Sindri.

## Scope, pool and reproduction

The [frozen study](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md) concerns a different, rejected rule. [PR #37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) merged at 54bc5aa50022c6ae585dfbeae5081875f9fc6aae. The controller reported 709/709 accepted per target, ARM64 1797937986617265974-5b62a1cffd6c and x86 1797937986260701216-dab1de69df6b. It reported 59/144 shared decode discrepancies including 32 outcome changes, CPU 18.30/7.15 hours and peak RSS 27.4/22.6 MiB. [#34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34) remains complete at 25 per target. Recounting the published [#39 rows](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) gives 10,368/10,352 primary pairs excluding smoke, bridge and x86 pilot, 62/46 gains and 1/0 exact-to-wrong transitions, no noise deliveries in 192. The private task directories were unavailable. Receipt verification, digests, bridge details, [pool_gate.py](pool_gate.py) and [payload_audit.py](payload_audit.py) remain pending.

Use the private working directory from [gate530-results.md](gate530-results.md), or reconstruct its 18 historical captures and six fades as below. No need to replay unrelated panels. Use the same source cfe6fb9130ac96556e3358390fef26f396f9be6f and the research checkout's tests/wid0_integrity on PYTHONPATH. Linux x86_64 AMD EPYC 9V74, GCC 14.2.0 C++17 -O2 -static -ffp-contract=off, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. Native probes use -pthread. Synthetic WID 0 SHORT, 9,600 samples/s, −3 dB relative to 3 kHz, 0.5 Hz Gaussian Doppler, ±75 Hz paired with ±20 ppm. First screen uses 0.5/1/2 ms taps, −6/0/+6 dB delayed relative power and 300–2700, 450–2550 or 300–2350 Hz filters. Second uses 450–2550 Hz on duals. The generators specify exact combinations and seed assignments, with real-first draws, payload stream 13, noise 1 and channels 100/101. Historical inputs retain their settings. No recordings, equipment, production edits or pool requests.

```bash
umask 077
export OPENBLAS_NUM_THREADS=1
# Only for reconstruction in empty private scratch
python3 "$PYTHONPATH/prepare530.py" "$MODEM_SOURCE"
python3 "$PYTHONPATH/probe530.py"
python3 "$PYTHONPATH/capture530.py"
python3 -c 'from fades530 import cases,capture; [capture(*t) for t in cases()]'
python3 -c 'import bypass529 as b; b.build()'
# Native and held-out checks
python3 "$PYTHONPATH/native531.py"
python3 "$PYTHONPATH/check531.py" check
python3 "$PYTHONPATH/check531.py" fresh
python3 "$PYTHONPATH/totals531.py" check
python3 "$PYTHONPATH/totals531.py" fresh
python3 "$PYTHONPATH/timing531.py"
python3 "$PYTHONPATH/gram531.py"
python3 "$PYTHONPATH/fast531.py"
python3 "$PYTHONPATH/stop531.py"
python3 "$PYTHONPATH/pending531.py"
python3 "$PYTHONPATH/stress531.py"
python3 "$PYTHONPATH/delay531.py"
python3 "$PYTHONPATH/lag531.py"
```

The 14-case timing count also uses the earlier fresh and second challenge captures. If rebuilding just that audit from empty scratch, call capture on gate530.fresh() and challenge530.cases() before timing531.py. Reuse ready directories where available. Investigate partial directories before retrying. Keep every raw capture and executable outside Git.
