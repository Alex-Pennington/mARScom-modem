# WID 0 SHORT · predicting timing through adjacent payload failures

**December 24, 2026. Keep factor 2 and native recovery.** Separate gain fits resolved two adjacent words on exposed case 5310204. In the frozen check all eight pairs kept their original decisions and none reached the intervention. No fresh gain was demonstrated. Close this check. Both the clock model and the payload ranking need qualification.

## Can an earlier phase estimate resolve both blocks?

[Timing instrumentation](clock537.py) recorded the native timing correction at each block entry on private synthetic replays. All five replays matched the earlier audio digests, receiver outputs and every logged grid byte. On 5310204 the correction moved from −0.065 sample at block 2 to +0.024 and +0.057 at blocks 3 and 4. The preamble receiver estimated +65.99 ppm. The generator used −20 ppm. Only receiver observations enter the estimators.

[Phase estimates](phase537.py) used the full preamble delay and band from the previous experiment. At 9,600 samples/s, advance both templates by the chosen phase, including the target block's native timing correction. Estimate the residual on a one-eighth-sample grid from −2 to +2. Split the known preamble into guarded halves with independent complex path gains for each frame. Separately fit the last agreed block with quadratic complex gains on alternating groups of five Walsh intervals trimmed at both ends. Freeze the four estimates before scoring disputed samples. Within each target, hold the received center samples, adjacent-integer projected list, delay and native guard fixed. The full-list comparisons use shared gains from the mean Walsh waveform, a quadratic fit per word and a quadratic fit per word excluding each four-interval group plus guards. The projection stage sees the entire word. Only the gain fit holds samples out.

[Scores](score537.py) below show errors in the winning word at block 3, followed by the guarded truth margin at both blocks. Margins are per thousand of observation energy over the strongest alternative. Block numbers start at zero.

| Timing source | Template shift | Shared errors | Fitted errors | Guarded errors | Guarded margin at 3 | At 4 |
|---|---:|---:|---:|---:|---:|---:|
| Native center | 0 | 21 | 0 | 14 | −4.038 | +4.550 |
| Preamble first half | +0.375 | 21 | 0 | 0 | +2.409 | +11.394 |
| Preamble second half | +0.250 | 21 | 0 | 0 | +0.224 | +8.955 |
| Prior subset A | +1.250 | 11 | 0 | 0 | +9.900 | +29.257 |
| Prior subset B | +1.500 | 11 | 0 | 0 | +10.719 | +32.097 |

Truth was in both lists of 10,957 and 10,519 words. All four new estimates ranked truth first at block 4 for every model. The shared fit failed all four at block 3. Timing alone cannot confirm a winner. On 5350502 block 5 and 5360502 block 9, both preamble predictions displaced the correct guarded word by 25 and 5 bits respectively. The prior estimates restored both. The latter still lacked a measured lag. On exact controls 5360503 block 2 and 5351501 blocks 7 and 8, every center and phase choice retained truth.

## Test of accumulated clock error

[Drift estimator](drift537.py) fits an intercept and slope on three consecutive earlier agreed words, separately for each guarded group subset. It normalizes residuals by each block's energy and fits independent quadratic gains per block. The receiver's clock ratio changes the step across block origins. Its sampling grid cancels that ratio within a block. Apply the two terms separately. Check each drift fit on the opposite subset against an optimized intercept with zero slope. Agreement of earlier decoded words is observable and can still be wrong. Both splits share the preamble model and the same burst.

* 5310204 gave +0.70 and −12.69 ppm. Both fits improved held-out residuals. Shifts were +1.629/+1.806 at block 3 and +1.996/+2.241 at block 4. Both guarded rankings selected truth by at least 11.025 and 35.483 respectively. Shared gains picked the same 26-error rival on block 3 for both splits.
* [Cross-prediction](cross537.py) trained gains on each competing word in turn. Even with the 26-error rival as training input, truth ranked first across the full list in both splits. Its pairwise leads were 15.621 and 14.230. Dropping the single most favorable test group from each sum still left 4.216 and 3.180. This is a sensitivity check with the other fits fixed. On the four constant phase predictions, removing one group could reverse each rival-trained comparison.
* [Paired parser replay](replay537.py) preserved all unedited passes and the 32 marker bits. Both choices produced an end at bit 384. Shared gains left 26 bad bits at block 3. Guarded per-word fits restored all 384 bits. The [earlier stop-only replay](transfer536-results.md) had left 23 errors in block 4. These are diagnostic counterfactuals on one exposed miss.
* [Drift controls](compare537.py) selected correct words on all scored challenge blocks. The held-out clock fit degraded on one split each for 5350502 and 5351501. The clock gate would abstain. 5360502 remained vetoed on lag. 5360503 had too little agreed history. This does not establish clock accuracy in general.

## Frozen paired screen

[Guard](guard537.py) and [pilot](pilot537.py) frozen by 3da1102ceea2374fc0102ae063bf7efbb366090f before decoding. Require a weak missing stop, stable preamble, measured lag, agreed prefix, three earlier blocks and two positive held-out clock improvements. Require a unique common choice from full and guarded per-word fits under both clocks. When the shared winner differs, require the guarded word to win the complete list with gains trained on either winner and retain its pairwise lead under deletion of any single group's contribution. Permit only one adjacent disputed successor with unchanged endpoint and parser counters on replay. Require full payload words, a natural marker and agreement elsewhere. Preserve existing deliveries.

| Payload | Channel | Condition | Stock and candidate |
|---|---|---|---|
| 5370501 | 5370362 | new dual − | missing, zero completed blocks |
| 5370502 | 5370235 | new dual + | exact 288 bits |
| 5370503 | 5370358 | new dual − | missing, earlier recovery change |
| 5370504 | 5370329 | new dual + | missing, disputed prefix |
| 5370505 | 5310054 | reused channel − | missing, short history |
| 5370506 | 5310054 | reused channel − | missing, disputed prefix |
| 5370507 | 5370385 | single + | missing, no measured lag |
| 5370508 | 5370386 | noise − | no delivery |

Four disjoint duals gave 1 exact, 0 wrong, 3 missing per arm. Two additional payload and noise draws reused the original channel. Both remained missing. Both controls remained missing. No loss or new wrong occurred. Zero interventions means the required fresh exact gain failed and there is no eligible-case safety estimate. Do not enlarge the screen.

## A different adjacent failure on 5370503

The following tests are post hoc. The frozen decision stays missing. [Reverse-order audit](reverse537.py) found that block 3 at quality 0.2522 had 25 first-pass errors, 14 refined errors and 18 after recovery. Block 4 stopped at quality 0.2200 with 14 and 18 errors. Both earlier drift fits improved on their opposite chip subsets. The native clock was −119.04 ppm. The two predictions were −27.11 and −16.83 ppm against a simulated −20 ppm.

* All six rankings on block 3 chose truth among 6,003 words. The block 4 list of 8,696 words missed truth by at least five bits. The three models chose words with 18, 21 and 28 errors on both splits. Rebuilding projections at the predicted rate and aligned timing added 38 words, none closer than 13 errors.
* [Labelled parser intervention](omission537.py) supplied the known block 4 word only. The receiver delivered 424 bits with 18 errors in block 3. Adding the receiver-selected block 3 repair restored all 424 bits at the same natural marker. Block 5 still had an outside disagreement. Neither replay is eligible. On control 5370504, the first pass in block 8 had ten errors and refinement corrected all ten. The observed delay was 8 samples. The preamble fits split between 10 and 11, and both prior subsets hit the −2 sample search boundary. Preserve abstention.

### Does additive noise explain the omission?

[Noise isolation](noise537.py) regenerated the noisy input byte for byte and split it into the noiseless filtered waveform and the difference. Acquisition, carrier correction, timing and pass decisions all used the original noisy waveform. Only the diagnostic logger sampled each component separately. Recombination matched every complex observation within 3.1e−15. The center-grid ratios of signal to noise energy were −7.91 dB at block 3 and −12.85 dB at block 4. These are local, post-filter ratios distinct from the configured −3 dB referenced to 3 kHz.

On both drift splits the center projection included the correct block 4 word at zero and half noise amplitude, and omitted it at full amplitude. Inserting that word only for scoring gave these ranks against the original list. A half-amplitude noise term means about 6.02 dB less noise power. The comparisons share one noise draw.

| Block 4 scoring rule | Zero noise | Half amplitude | Original amplitude, A / B |
|---|---:|---:|---:|
| Shared guarded gains | 1 / 1 | 1 / 1 | 3,188 / 2,852 |
| Per-word full fit | 1 / 1 | 1 / 1 | 237 / 221 |
| Per-word guarded fit | 1 / 1 | 1 / 1 | 1,859 / 1,733 |
| Fixed gains from clean shared waveform | 1 / 1 | 1 / 1 | 80 / 73 |
| Fixed gains from clean observations and true word | 1 / 1 | 1 / 1 | 39 / 38 |

[Clean-gain sensitivity](ceiling537.py) used the same gains for all rivals at all three noise amplitudes. With clean truth-trained gains, the strongest full-noise rival differed by 21 bits. It overtook truth at amplitude 0.7947 and 0.7951 on the two splits. The unnormalized pairwise score was affine in amplitude to 1e−9. This is a pairwise crossing, not the first possible loss across the entire list. Block 3 stayed first on both splits. The experiment isolates an additive-noise effect on both candidate generation and ranking. Neither adding truth to this list nor improving these gain estimates alone rescues block 4. The clean fit is a model-dependent diagnostic, not an optimal decoder bound.

## Reproduction and limits

Parent 5ee77e9204a15fbb70cc037cbdf7ee9603056051 on sindri/dsp-research. Use [the pinned build](transfer536-results.md#reproduction), modem cfe6fb9130ac96556e3358390fef26f396f9be6f, Linux x86_64 EPYC 9V74, g++ 14.2.0, C++17 -O2 -static -ffp-contract=off -pthread, factor 2, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. All five prior binary hashes matched. SHA-256 of clock537/probe was 73fa13f775d92d9ede80a760adae2380ca04015f36f8851d430a3766dbb84825 and noise537/probe was aa951aa25ff67d30a68e0f522cb8bda88e28b78efc12ace19909f7ed025eb8c5.

Fresh cases used synthetic SHORT, real-first draw order 1, −3 dB over 3 kHz, 9,600 samples/s, equal power paths 1 ms apart, Gaussian Doppler 0.5 Hz, 450–2550 Hz and matching ±75 Hz and ±20 ppm. Select four channels by comparing adjacent simulated path magnitudes against 5310054 blocks 3–4 among 384 channel draws, before any new decoding. Matched starts were 6, 3, 4 and 9. Payload IDs 5370501–08, noise 5370601–07, null source 5370386. Only the four new duals qualify for the pilot gain condition.

The 33 static timing comparisons took 162.09 Python CPU seconds and the 12 drift comparisons 61.43 seconds, excluding list generation, replay and compilation. Costs include all three observation columns and direct checks, and do not estimate production latency. The original drift spline included three extra zeros before interpolating. A fractional-delay equality check failed by 3.23e−11. Matching the 125-sample impulse train exactly restored zero difference on ten checks. Recomputing six prior comparisons changed scores by at most 5.19e−15 and preserved every winner. A cache identity assertion also caught stock and resumed traces sharing a path. They now have separate keys. After the pilot, the 5370504 diagnostic exposed a phase-boundary assertion. The current code explicitly abstains there. The original frozen pilot stopped that case at the disputed prefix, before estimating phase.

Keep private inputs, waveforms, lists, scores, and receipts outside Git. Use a clean private directory with modem/ pointing to the pinned tree and PYTHONPATH set to the absolute tests/wid0_integrity directory. Reuse verified completed stages, including existing 536 records. The first commands reconstruct only the required archived data if absent. The frozen pilot is complete. Run these commands only for reproduction with missing caches. For the exact pre-boundary pilot code use 3da1102ceea2374fc0102ae063bf7efbb366090f through pilot537, then this directory's final revision for the post hoc diagnostic.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
python3 "$PYTHONPATH/build536.py"
python3 "$PYTHONPATH/recover536.py"
python3 - <<'PY'
from capture530 import capture
from delay531 import profile
from suffix536 import run
capture([5360037,-3,75,20,1,6,300,2700,'dual','0'],1,5360502,5360602)
profile(5360502)
capture([5360343,-3,75,20,1,0,450,2550,'dual','0'],1,5360503,5360603)
run()
PY
for step in clock phase score drift compare replay cross guard pilot reverse omission noise ceiling
do
    python3 "$PYTHONPATH/${step}537.py" > "${step}537.private"
done
```

## Decision and handoff

Keep recovery disabled for this experimental rule. No fresh qualifying gain. The live issue is whether the 21-error rival is intrinsically favored by the noisy observations or benefits from treating correlated filtered samples as independent. Next, freeze the original 5370503 block 4 list plus the labelled diagnostic word, both predicted clocks and clean fitted gains. Adapt the impulse-response check in noise518.py to 450–2550 Hz and the fractional coordinates of this capture. Verify predicted covariance against the saved noise component and compare whitened and ordinary residuals on the same list. Skip the previously rejected front528.py whole-input weighting. Use block 3 as the paired positive control, plus 5310204 and exact 5360503. Check conditioning, rank, rival crossings and held-out gains before considering any receiver-only approximation. Never use the clean signal or true word for release. Keep block 5 disagreement, zero-lag and partial-word protections active. Do not expand either inactive screen.

[PR 37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) and [issue 39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) still provide controller aggregates. The 709 receipts per target, 59/144 shared decode differences, 32 outcome differences and resource figures remain controller-reported. The published cells give 10,368 + 10,352 fresh primary pairs, 108 gains and one ARM64 exact-to-wrong loss, zero of 192 noise accepts. Private task exports remain unavailable for independent pool_gate.py verification. Issue 34 still reports 25 accepted per target. No pool submission or default change.
