# WID 0 SHORT · gain transfer and timing in weak payload blocks

**Decision, December 24, 2026.** Keep native recovery and factor 2. Reject gain transfer from the preceding block as confirmation. The current-block alternative repaired two known misses but had no eligible correction in six fresh pairs. Close that screen. Later diagnostics below use exposed cases and do not count as gains.

## Does the preceding block predict the disputed word?

[Transfer](transfer536.py) compared a constant fit from the last ten Walsh intervals of the preceding agreed word, a linear extrapolation from that whole word, and separate complex quadratic path gains fitted from the current block's mean waveform over the four possible Walsh symbols at each position. The third model shares the gains across all candidate words. Each comparison freezes the same received observations and union of the receiver passes and nominal and filter-matched projections at both adjacent integer spacings and three timings. This is a projected list, not exhaustive decoding. Ranks are one-based, block indices zero-based, delays signed samples at 9,600 Hz. A margin is 1,000 times the difference in explained energy divided by observed energy against the best other word.

| Payload and block | First / refined bit errors | Words | Delay samples | Correct rank, constant | Linear | Current mean |
|---|---:|---:|---|---:|---:|---:|
| 5350503 / 5 | 26 / 0 | 4,862 | 9.75, 10 | 137–252 | 13–22 | 1 |
| 5302203 / 2 | 20 / 0 | 6,754 | −10.5, −10.25, −10 | 2,465–4,121 | 5,125–5,409 | 1 |

Constant transfer favored refinement over the first pass at every timing on both targets. Other words won every time. Linear transfer even favored the first pass on 5302203. A two-word test would miss the ambiguity. On 5350502 block 5 both passes were wrong by 20 and 19 bits respectively. The current mean still favored refinement over first on every comparison, with a much stronger rival.

[Confirmation](confirm536.py) excludes one or four consecutive Walsh intervals plus the native guard on each side from the gain fit. Require a unique positive win by the original refined word at every tested timing, spacing and width. Retain measured lag, stable preamble, a weak stop with agreed refined and final passes, agreement everywhere else, full payload word and native unedited EOM. Projection sees the full block. Held-out gain estimation does not make the candidate search independent.

* All 30 correlated comparisons favored truth. Worst leads were 11.473 and 4.954 respectively. Diagnostic parser replay restored 400 and 152 exact bits. Trial cost was 2.613 and 3.018 Python CPU seconds excluding child processes.
* 5300401 and 5310204 failed rank. 5320602 lacked measured lag. All stayed missing. The resumed second stop on 5350502 also failed rank. Delivered 5350501 remained wrong with 53 errors in 352 bits and 5351501 remained exact at 456 bits.
* A later [path-ratio ablation](ratios536.py) used identical four-interval exclusions at the integer preamble spacing. On 5350503 even a constant complex multiplier of the previous path pair worked. On 5302203 a shared quadratic multiplier lost late to an 18-error word, and independent linear fits lost to a 21-error word. Only separate quadratic fits won all three timings among these six models. This shows sensitivity to the model, without identifying physical path motion.

## Frozen paired check

[Disjoint pilot](pilot536.py) frozen at ffa65083c0cb93e8f1d7b59fa7785ef8e8de41bc before decoding. Require at least one exact gain, no exact loss or newly wrong delivery, unchanged controls and no noise delivery. Select four synthetic channels by path magnitudes alone from 384 sequences, using two archived fade shapes. This is a conditional screen with no population estimate.

| Payload | Channel | Second path dB | Offset sign | Stock and confirmation |
|---|---|---:|---|---|
| 5360501 | 5360246 | 0 | − | exact 120 bits |
| 5360502 | 5360037 | +6 | + | missing at block 9, no lag |
| 5360503 | 5360343 | 0 | + | exact 456 bits |
| 5360504 | 5360054 | +6 | − | missing at block 0 |
| 5360505 | 5360385 | single | + | missing at block 8 |
| 5360506 | 5360386 | noise | − | missing, no delivery |

Both arms had **2 exact, 0 wrong, 4 missing**. No eligible intervention, gain, loss or new wrong. This cannot establish safety or efficacy on eligible cases. Do not extend the screen.

## Why did the later block fail?

[Within-burst audit](paired536.py), after the check. On 5360502 the measured peak ratio was 0.29749, below 0.45. A separate preamble model favored −10.25 samples in all four folds. On disputed block 1 the refined word corrected 28 errors and ranked first on 27/27 comparisons. At block 9 the two passes had 24 and 26 errors. Truth was present among 5,999 words and won all nine in-sample quadratic fits. Held-out shared gains sometimes preferred 10-, 12- or 23-error rivals. Behind both vetoes, replaying only the center quadratic choice at block 9 produced a natural **480-bit exact** delivery with the earlier dispute still present. Count this as missing in the frozen check.

[Per-word guarded fits](refit536.py) held the list and sample indices fixed at the full preamble spacing. Direct least squares checked winners, runners-up and sentinels to absolute tolerance 1e−10. On 5360502, one-interval exclusions worked at all timings. Four-interval exclusions still lost late by 0.367 to the 23-error word. Scoring both words with gains trained on the center choice gave it a late lead of 1.970, while training on the rival gave it −0.128. On exact 5360503 block 2 the shared fit lost late to a 25-error word but either word's fitted gains preferred truth. At the second stop of 5350502 a 25-error rival still won late with every per-word model. Python CPU for full quadratic and both guarded refits was 5.70, 8.14 and 9.45 seconds respectively, excluding projection and replay.

[Crossed phase test](timing536.py). Native early and late observations move by −1 and +1 input sample. Previous comparisons used a fixed template to stress relative alignment. Shift both path templates by the corresponding sample coordinate while keeping the observations, spacing, list, guard and gain basis fixed. Report late truth leads with four-interval exclusions.

| Seed / block | Delay | Shared fixed | Shared aligned | Per-word fixed | Per-word aligned |
|---|---:|---:|---:|---:|---:|
| 5360502 / 9 | −10.25 | −5.217 | +3.135 | −0.367 | +1.903 |
| 5360503 / 2 | −10.75 | −2.857 | +7.170 | +4.408 | +16.696 |
| 5350502 / 5 | +19 | −9.339 | +1.756 | −10.166 | +5.102 |

All three lost late under the fixed shared model. All three won with the aligned one. The same aligned scoring retained both archived refinements and both correct projected replacements on 5350501. This isolates a relative phase effect in the scoring test. Aligned observations largely resample the same waveform. They cannot substitute for robustness to an unknown timing error or independently confirm a payload.

[Quarter-sample stress](residual536.py) applied ±0.25 additional input sample to each aligned template at the full preamble spacing. Nine of eleven exposed blocks gave the right word at all six settings, including 5360502 block 9 (worst lead 0.827), 5360503 block 2, both archived refinements, both adjacent blocks on wrong 5350501 and exact 5351501, and the first-pass word on 5300401. Leave the split marker missing. On 5350502 block 5 all negative offsets selected a word with 19 errors and all positive offsets selected truth. **5310204 block 3 selected the same 21-error word six times**, with truth trailing by 7.957–14.088. Reject phase stability as a standalone safeguard.

## Stable errors and the next decision

[Cross-fit comparison](rival536.py). At the center observation of 5310204 block 3, shared gains picked a 21-error rival, in-sample quadratic fitting picked truth, and four-interval per-word fitting picked a different 14-error rival. Truth ranked 413, 1 and 10 respectively out of 10,957. Using only the shared winner and the quadratic winner, the true word trailed by 2.616 under gains trained on the wrong word and led by 7.769 under its own gains. On 5350503 and 5302203 all three models chose truth at all timings at the full preamble spacing. Keep disagreement as a veto. These examples cannot validate agreement as a release condition.

[Suffix audit](suffix536.py). Behind the veto, selecting only the center quadratic winner at block 3 reproduced a 384-bit wrong EOM with all 23 errors in block 4. The next block's first, refined and emitted words had 26, 29 and 23 errors. Truth was among 10,519 projected words. The early observation gave truth for all three models. At center the shared fit picked a 19-error rival by 0.636, while the quadratic and guarded per-word fits chose truth by 8.831 and 4.550. At late timing all three were wrong. The unresolved failure is selection on two adjacent blocks, even when both lists contain truth. The suffix was never edited.

**Next bounded test.** Estimate absolute sampling phase without using either disputed word. Start from the known preamble and the last agreeing full block before 5310204 block 3. Compare estimates on disjoint chip subsets with guards, then freeze the predicted phase before scoring blocks 3 and 4. Retain the same candidate lists, preamble path spacing and observations. Compare against the fixed center and the shared-gain and guarded per-word rankings. Test whether both blocks simultaneously rank truth first under the independent phase predictions. Challenge on 5350502 block 5, with 5360502 block 9 as a zero-lag veto and 5360503 block 2 and 5351501 blocks 7–8 as exact controls. Reject a phase rule that requires outcome-based timing selection, damages an exact control or leaves an unresolved dispute. Preserve the partial-word and natural EOM checks. Only if an implementable rule survives, freeze a new disjoint paired mechanism check with single and noise controls. Keep the 536 pilot closed. No large local panels.

## Reproduction

Research parent cf491dc8b5fff6a41a936b2e5d66099f3c6e5b11. Linux x86_64 EPYC 9V74, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, g++ 14.2.0 with C++17, -O2 -static -ffp-contract=off -pthread and M110D_WALSH_FING_THR=2.0 for the probes. The three [previous probe hashes](delay535-results.md#reproduction-and-limits) matched. SHA-256 for oracle532/probe was 16f7d41c3dc686a3383c6e4c115a15e306fbebc56bd101a45b76c5ca47c5ae87 and delay531/probe was 833569f907079082ea61fc6d5ca4ec0cd6cb87aa04bca54404d5047f05e5e668.

Use private scratch with modem/ pointing to source cfe6fb9130ac96556e3358390fef26f396f9be6f and PYTHONPATH set to the absolute research tests/wid0_integrity directory. Keep captures, traces and scores outside Git. Rebuild only if missing. Skip completed stages and check cached digests before reuse. The [recovery script](recover536.py) reconstructs eight records and the necessary continuation from the first stop. Use [capture530](capture530.py) to check the logged probe against stock on identical synthetic input, allowing only the instrumentation timer count.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
for step in build recover transfer confirm pilot paired ratios refit timing residual rival suffix
do
    python3 "$PYTHONPATH/${step}536.py" > "${step}536.private"
done
```

Synthetic SHORT at −3 dB relative to 3 kHz, 9,600 Hz sampling, draw order 1, 0.5 Hz Doppler, ±75 Hz and matching ±20 ppm. Fresh dual paths separated by 1 ms. Bands 450–2550 Hz for odd payload IDs and 300–2700 Hz for even. Noise seeds 5360601–05 and null 5360386. The same input is used in both arms. All post-screen diagnostics use existing cases. Do not add them to validation counts.

## Pool evidence boundary

[PR 37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) and [issue 39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) still support the [prior aggregate decision](delay535-results.md#pool-evidence). The controller reports 709 accepted per target. Published cells again sum to 20,720 primary pairs after exclusions, 108 gains and one exact-to-wrong loss, with no noise deliveries in 192. This arithmetic does not independently verify task identities, 59 decode discrepancies across 144 shared cases, resource use or individual payloads. No verified private exports available for pool_gate.py or payload_audit.py. Issue 34 has no new evidence. Keep L rejected and do not request new runs.
