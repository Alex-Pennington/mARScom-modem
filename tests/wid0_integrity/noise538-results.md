# WID 0 SHORT · Noise correlation and destructive recovery

**December 24, 2026. Keep factor 2 and native recovery.** Close the covariance rescue test on 5370503. On this draw even a simulator with exact knowledge of the channel favored 25 alternatives to the correct block 4 word. On wrong delivery 5350501 the exact channel strongly preferred the transmitted words over every native choice on both damaged blocks. The two failures call for different responses. Preserve the weak stop on the former. Trace lost evidence in the latter.

## Frozen test and measurement checks

Start at [ddac821](phase537-results.md). The hypothesis was that neglecting correlation let the 21-error rival win on 5370503 block 4. Require a reversal and first place under both predicted clocks with controls preserved before considering any receiver rule. Freeze the 8,696 original words, add truth only as a labelled diagnostic, and keep the clocks and four-interval guarded gains fitted on clean truth fixed across noise levels. Also test the frozen shared gains from the noisy observation. Neither the augmented list nor clean training is available to the receiver. All scores are offline diagnostics.

[Lock reconstruction](lock538.py) used stream 1 of the original noise generator, the actual 450–2550 Hz filter at 9600 samples/s, real mixer input, SRRC and linear interpolation. Checked saved burst hashes, pass results and clean plus noise closure, including the resumed 5310204 trace. All three bursts are the archived −3 dB (3000 Hz reference), equal-power 1 ms dual fades with 0.5 Hz Doppler. 5370503 and 5310204 use −75 Hz and −20 ppm, 5360503 uses +75 Hz and +20 ppm.

[Covariance](cov538.py) undoes the residual frequency rotation and integer carrier phase. With fractional position u, the real-input complex kernel is exp(jωk) times ((1−u)h[k] + u h[k+1]) for k from −33 to 512. An initial −17 cutoff failed direct reconstruction because the actual SRRC extends 32 samples before center. The corrected impulse reproduced every unit-noise grid within 2.51e−11 maximum complex error. Cross-correlate real and imaginary taps at stride two, retaining both cross terms in the block Toeplitz covariance. Relative Frobenius errors over lags 0–16 were 8.97–13.16% on individual saved draws and 1.96–3.89% on 16 independent streams 5381101–16. These are fixed-coordinate checks, conditional on the archived lock. They exclude acquisition variability.

Use banded Cholesky on the covariance plus a diagonal load times mean component variance. At loads 0.1, 0.01 and 0.001, conservative condition number bounds were 49, 472 and 4,710 respectively. No unregularized inverse. [Ranking](rank538.py) checked ordinary shared scores against the saved lists, weighted contrasts against direct residuals and the covariance quadratic form against the adjoint white-noise response. No whole-input weighting.

## 5370503 block 4

Each pair of numbers follows the two frozen drift fits. Crossing is the multiplier on this particular additive noise at which the original 21-error rival ties truth. Full noise is 1. The winning competitor can change.

| Load | Clean-trained truth rank at full noise | Original rival crossing | Noisy shared-gain truth rank |
| --- | --- | --- | --- |
| Ordinary | 39 / 38 | 0.79474 / 0.79507 | 3188 / 2852 |
| 0.1 | 30 / 28 | 0.85488 / 0.85449 | 2317 / 1876 |
| 0.01 | 38 / 30 | 0.87365 / 0.87500 | 2141 / 1642 |
| 0.001 | 43 / 37 | 0.85881 / 0.86087 | 2052 / 1738 |

With clean training, truth won at zero and half amplitude throughout. The ordinary clean lead of about 3.50 contrast standard deviations was overcome by a −4.40 deviation noise projection. Even at load 0.01 the lead was only 3.81 against −4.35. The rival was selected after seeing noise, so these values cannot furnish a prespecified tail probability. With the same 16 independent noise streams as the covariance check, that rival never won against truth. One draw displaced truth somewhere in the ordinary list on both fits, zero did with loading. The fits share observations and the original list depends on the old noise.

[Exact-channel contrast](channel538.py) fixed the actual TX normalization, timing, fade, gain, frequency, neighboring words and noise variance. Use 120 single-symbol alternatives per block and linear superposition to score the entire frozen list. Verified natural TX encoding of the rival against this construction within 1e−10, regenerated audio SHA and clean/noise grids. On the full 72,190-sample burst before the receive passband filter, white squared residual ranked truth 26th. The leading alternative was 27 bits wrong and the old rival crossed at 0.94041. At exact-channel locked samples ranks were 43, 30, 33, 39 in table order. Block 3 ranked first in every exact-channel comparison. This rejects an explanation based solely on receiver gain, timing or covariance errors for block 4 within this fixed-scale model. It gives no universal decoding bound. Inserting truth alone cannot rescue this list. Restoring the stop can expose 18 earlier errors, as in 537.

## Paired checks and decision

Both fits kept truth first on 5370503 block 3, 5310204 block 4 and exact 5360503 block 2 with all loads and both fits of the gains. On 5310204 block 3, ordinary shared ranks 22/30 improved to 1/1 at 0.1 and 0.01 but fell to 35/44 at 0.001. Clean-trained ranks were first throughout. On 5360503 the two prior phase estimates replace drift because too little history agreed.

[Disjoint check](paired538.py) compared ordinary and load 0.1 shared scoring using the original unaugmented lists, recomputing guarded gains on each new draw. Eight draws starting at each of 5381201, 5381211, 5381221 and 5381231 respectively covered 5310204 blocks 3 and 4, 5370503 block 3 and 5360503 block 2. Both timing predictions selected truth in both arms for all 32 pairs. Zero gains, losses, disagreements or newly wrong agreements. No demonstrated advantage. Excluded 5370503 block 4 because truth was absent. These are fresh noise controls on existing fades, locks and lists, not fresh end-to-end deliveries. Keep the 536 and 537 screens closed.

## A different mechanism in delivered payloads

[Direct paired replay](delivered538.py) re-encoded each distinct native word through the same simulator, verifying the reference and final payload slices. The following are conditional Gaussian log likelihood differences in nats on the white observation before filtering, with the original variance and peak fixed. Positive numbers favor the transmitted word.

| Case and block | First / refined / final errors | Truth advantage over first / refined / final |
| --- | --- | --- |
| 5350501 B4 | 25 / 17 / 27 | 200.852 / 86.207 / 146.924 |
| 5350501 B5 | 18 / 26 / 26 | 408.594 / 349.713 / 349.713 |
| 5351501 B7 | 23 / 0 / 0 | 125.923 / 0 / 0 |
| 5351501 B8 | 7 / 0 / 0 | 102.854 / 0 / 0 |

Block 4 recovery worsened the exact-channel fit by 60.717 nats and added ten errors. Block 5 refinement improved fit by 58.881 nats while adding eight errors. Vetoing only destructive recovery cannot fix the 352-bit delivery. The 456-bit control had zero measured lag and must stay protected. This comparison covers native choices only. Receiver access to the distinguishing evidence remains unresolved.

**Next test.** On 5350501 blocks 4–5, trace the first change of sign or loss of the lead over the three native choices. Compare the already identified receiver-selected replacements using exact filtered full samples, the cropped locked grid, preamble delay and pulse with fixed gains, then noisy shared and candidate-specific guarded gains. Freeze the replacements before reading labels. Isolate omission from scoring by checking the eight native parents against the projected list. Use 5351501 blocks 7–8 behind the zero-lag veto and ambiguous 5370503 block 4 as controls. Only pursue a receiver-only correction if both adjacent replacements survive without oracle data. Preserve full-word, lag, suffix and natural EOM protections.

## Reproduction and pool status

Use the private [537 setup](phase537-results.md) and pinned cfe6fb9130ac96556e3358390fef26f396f9be6f source. Reuse existing caches. Build probes only in a private working directory. AMD EPYC 9V74, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, g++ 14.2.0, compile_probe flags as in 537. With caches, rank538 consumed 15.33 process CPU seconds and 330020 KiB peak RSS, paired538 16.86 seconds and 227628 KiB. These are analysis costs. No receiver latency claim.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
for step in lock cov rank channel paired delivered
do
    python3 "$PYTHONPATH/${step}538.py" > "${step}538.private"
done
```

[PR 37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) and [issue 39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) unchanged. Summing published weak dual rows reproduces 10,368 + 10,352 primary pairs, 108 gains and one ARM64 exact-to-wrong, with zero accepts across 192 separate nulls. L remains rejected. The controller reports 709 accepted per target, 59 of 144 shared discrepancies, 32 outcome differences, CPU 18.30/7.15 h and peak RSS 27.4/22.6 MiB ARM64/x86. No private task exports found for independent pool_gate.py checks. Issue 34 still reports 25 accepted per target. No submissions or changes to defaults.
