# WID 0 split reversals under fixed noise

December 26, 2026. **Reject the correction as a delivery rule.** Keep factor 2, both original support requirements and all existing admission and delivery guards. One recovery error was sensitive to timing, but the proposed change failed on a different rival and regressed the positive control. Zero new guarded deliveries established. No disjoint message panel was warranted.

## Why the input-35 rival won

[Margin decomposition](margin549.py) retains the center full-word winner from the eight original and three history lists. Force a flip of zero-based trellis input 35 even when absent from the union. All four nominations on 5411503 B5 were correct. Only the gain fit excludes the scored half. The list itself saw the waveform. All results are conditional on archived acquisition, preceding agreement and fixed propagation.

For each alternating 96-sample split, train on guarded interiors, excluding the predicted digit and guard. Positive residual energy difference favors the nominee. Compare the interval precision against joint covariance restricted to the actual 1,248 scored samples before inversion. Use relative loading 0.001. The complex approximation uses the receiver frequency. The real-input check also uses recovered fractional coordinates and is diagnostic only.

| 5481007, even training | Early | Center | Late |
|---|---:|---:|---:|
| Local Walsh response, interval | −4.674 | −4.567 | −3.864 |
| Local, joint complex | 1.342 | 2.343 | 10.901 |
| Local, joint real | 1.261 | 1.675 | 11.211 |
| Full superposition, joint complex | −6.156 | −5.207 | −3.945 |

At center, fitted noiseless separation 28.538 plus template mismatch −2.835 gave 25.702. Adding training noise alone contributed +1.461 and scoring noise alone −22.897. Their interaction contributed −8.833. Either noise source alone left the sign correct. The ten changed digit indices were 0, 1, 7, 11, 12, 16, 18, 23, 25 and 30. Corresponding net contributions were 0, 1.978, −0.119, 2.328, 0.408, 0.379, −3.596, −3.475, −2.961 and 0.491. Digit 0 was outside this scored half. The script checks individual interval margins at all timings against the original predictor.

Across 5481005–08 the local interval score won 21/24 comparisons. Both joint variants won 24/24. These are correlated splits on one fade. [Stability checks](stability549.py) found center ranks of 21 and 51 among 678 with local joint complex scoring on 5481007. Even against input 35 alone, 15/240 score deletions and 26/240 nested refits failed. Each refit removes the omitted interval and its guard from training too. Each score deletion removes the actual samples and updates the precision by Schur complement. [Independent masked solves](direct549.py) confirmed the center +2.343 became −18.243 after removing interval 30 and refitting. Exact synthetic templates gave +10.949 and +7.532 respectively and won all 240 deletions, minimum +5.195.

## Falsifying candidate-specific gain and timing fits

[Conditioned fits](conditioned549.py) used the whole candidate waveform for gain training. A shared midpoint or averaged gains each lost one nominal comparison on 5481007. Separate gains won all six against input 35 but lost 11 deletions and 16 refits. The noise-only nomination also beat that one rival with all three fits. It lacked both original supports and lost the common-component test. Never admit by a single pair.

[Timing ablation](alignment549.py) held the history carrier at 75.127 Hz. Profile two quadratic path gains per earlier agreed word, exclude the two edge intervals on each side, and minimize residual energy over sample phase and lag. Relative to receiver timing, B3 and B4 estimated +0.580 and +0.660 input samples. The pooled estimate was +0.616 with lag −19.040 versus preamble −18.75 at 9,600 samples/s. Rebuild both the history and target pulse models. No suffix training. On input 35, lag alone still failed five deletions and nine refits. Phase alone and both corrections cleared the pair. Joint correction had minimum refit margin +4.732.

[Shortlist challenge](challenge549.py) included the forced flip, prior held-out leaders and full-score runner-up. A failure suffices for rejection. Success on this subset cannot certify the full union. On 5481005, 5481007 and 5481008 no shortlisted rival won. On 5481006 the five-bit rival (inputs 13, 16, 17, 19, 20) won four deletions and five refits. On 5471002 a 12-bit rival won three nominal comparisons, 103 deletions and 83 refits. An eight-bit rival won six deletions and 12 refits. Noise 5472003 abstained before correction. [Phase alone](ceiling549.py) still failed two deletions and four refits on 5481006 and 20 and 51 against the control's 12-bit rival.

## Which reversals remain under exact simulation?

[Crossed noise](crossed549.py) kept the same preceding noisy history, candidate set, rotation and corrected pulse. Replace only current training or scoring samples with clean replay. Neither source alone produced a single failure against the five-bit or 12-bit rival. At late timing with even training and interval 23 omitted on 5481006, the refit margins were +41.685 clean, +10.207 scoring noise only, +35.458 training noise only and −3.146 together. The interaction was −7.126. At early timing with odd training and interval 17 omitted on 5471002, corresponding margins were +39.097, +4.593, +23.135 and −10.269. Here the two main effects suffice for reversal, with a +1.100 interaction.

With exact templates and complex weighting, all 240 score deletions per shortlisted rival on 5481006 were positive. The control lost six against the 12-bit rival, all on the even scored half. Separate direct covariance solves confirmed the worst deletion for every split. [Real-input verification](risk549.py) reproduced these signs with the fractional-phase kernel. For each nonempty omission and the uncut split, project the decision vector back onto the white input and verify the actual score equals its noiseless mean plus the raw innovation projection. Divide by its projected standard deviation. The weakest observed margins over timing and deletion were +0.510 SD on the five-bit pair and +0.552 SD on input 35 of 5481007. On the control, center even-half evidence fell from +0.290 SD to −0.088 SD when interval 12 was removed. Both 10 and 12 flipped individually at all three timings. These are six correlated observations of one innovation. Analytic Gaussian sign probabilities in the script condition on a fixed rival, fade and lock. Selection from the noisy list precludes treating them as modem rates.

[Noise scaling](leverage549.py) freezes that same 12-bit rival. For exact templates with score μ + aε, vary only the innovation amplitude a. The even-half crossings after removing 10 or 12 occurred at +1.738 to +1.904 dB of extra noise. The intact half crossed at +2.843 to +3.108 dB. The tested stress was +2 dB. The opposite half and joint full waveform stayed positive at that stress. This comparison explains why gain estimation alone cannot guarantee deletion stability. Combining halves is diagnostic only. Preserve both directions.

## Reproduction

Start from [the 548 setup](prune548-results.md) at fc26aad619230c91dc573e238701581e90a8229c and use the scripts through baae7e7e10a3b56b65c9f8e23f844de5ab5be291 on sindri/dsp-research. From the private synthetic trace workspace set PYTHONPATH to the absolute tests/wid0_integrity directory. Use the same factor-2 SHORT probes, dual equal power, 0.5 Hz spread, −3 dB SNR in 3 kHz, 450–2550 Hz passband. 5411503 B5 uses 2 ms, +75 Hz, +20 ppm and innovations 5481005–08 at nominal level. Control 5350501 B4 uses 1 ms, +75 Hz, +20 ppm with 5471002 at +2 dB extra noise. Null 5411502 B4 uses a 2 ms, −75 Hz, −20 ppm prefix followed by 5472003 stress noise alone. No new acquisition, fade or fresh message. Keep all raw traces and logs private.

Linux x86_64 Xeon Platinum 8573C, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, inherited GCC 14.2.0 C++17 -O2 -static -pthread -ffp-contract=off. The five signal rows of challenge549 used 30.23 process CPU seconds excluding fixture preparation, with anchor reuse. This is diagnostic compute only.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
for step in margin stability direct conditioned alignment challenge ceiling risk leverage crossed
do
    python -m "${step}549"
done
```

In the source directory, the SHA256 of C-locale sha256sum output for *549.py is e4d32d0767b51aa41364f6b30e552b41f37405d4bbf8cb2c2cb84c7ee499e01e.

## Next falsification

Start on 5481006 late, even training, omit 23. Test whether uncertainty in the fitted gains predicts the reversal. Form interval predictive covariance from the guarded training normal inverse projected through each candidate design plus held-out noise covariance. Include the log determinant. Compare to the same per-interval residual with fixed gains and noise covariance alone, at identical scale estimated from preceding agreement. Verify against a direct dense solve. Trace control 5471002 early, odd training, omit 17 and separately 10 and 12. Check 5481007 input 35. Treat interval sums as a surrogate. Require original support, all rivals, both directions, all timings, deletion and nested refit stability and null abstention before disjoint controls. Never replace the existing guards or fit on the suffix.

[Controller report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) and [published cells](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) are unchanged. The public counts still sum to 20,720 primary pairs with 108 gains and one loss to wrong. Private verified task exports remain unavailable. Run pool_gate.py and reconcile the 59 reported disagreements in 144 shared checks before any fleet inference. Keep L rejected.
