# WID 0 gain uncertainty and the five-bit reversal

December 26, 2026. **Reject this recovery rule.** Joint weighting changed the five-bit comparison on 5481006 from wrong to correct. The 12-bit rival still won the positive control 5471002. Keep factor 2 and all guards. These are conditional word comparisons. The original lists saw the observation. No additional guarded message delivery has been established.

## Test and falsification

Use the [549 fixtures](margin549-results.md) and its corrected pulse, history carrier, prior and frozen shortlist. Compare the original full-word nominee to the forced input-35 flip, earlier split winners and full-score runner-up. The shortlist can falsify a rule. Certification would require the full union. Positive margins favor the nominee. Labels enter only retrospective checks. The noise-only candidate 5472003 failed original support and common evidence before rescoring.

[Interval predictive scores](predictive550.py) use 24 complex coefficients and the previous agreed word's residual scale from a two-path quadratic fit. Train on the guarded interiors of alternating 96-sample segments. Exclude the predicted digit plus guard. In a nested refit exclude the deleted digit and its guard too. Use no suffix. The fixed cost uses noise covariance R with relative loading 0.001. For design X and training normal A, the predictive covariance in the same scale is R + X A⁻¹ X*. Use the complex quadratic cost divided by scale plus log determinant. The script verifies Woodbury and determinant-lemma results against independent masks and dense solves for all specified omissions and the intact probes.

| Draw and training split | Omit | Fixed interval | Predictive quadratic | With determinant |
|---|---:|---:|---:|---:|
| 5481006 late even | 23 | −5.745 | −3.804 | −3.727 |
| 5481007 center even | 30 | 5.527 | 5.141 | 5.160 |
| 5471002 early odd | 17 | −10.367 | −11.263 | −11.216 |
| 5471002 early odd | 10 | −3.239 | −4.778 | −4.746 |
| 5471002 early odd | 12 | −6.071 | −7.341 | −7.321 |

Across 40 omissions, two training directions and three timings, the five-bit rival won six fixed and five predictive refits. The 12-bit control rival won 78 and 100 respectively, plus three intact comparisons under both methods. A three-bit rival on 5481005 also won a refit under both. The one-bit comparison on 5481007 survived every omission and refit. Stop before a full-list run or disjoint message panel.

## Shared training samples

[Joint scoring](joint550.py) stacks digit predictions while preserving the exclusion mask of each digit. Let K map training observations to held-out predictions after subtracting the history mean. Let V combine complex sample noise with the gain covariance projected from the previous word. The residual covariance is D V D* for D = [I, −K]. Compare the original interval-trained K to a conditional predictor using the corresponding rows and columns of V for each digit. Predictions share samples across digits. This is a surrogate score conditional on estimated timing, frequency and history. Check the original means against direct guarded fits, fixed margins against a banded solve and a submatrix against explicit multiplication.

| Draw and omission | Fixed joint, scaled | Propagated fit | Conditional fit | Shared covariance |
|---|---:|---:|---:|---:|
| 5481006 / 23 | −2.907 | 5.916 | 6.437 | 4.601 |
| 5481007 / 30 | 6.390 | 7.166 | 7.188 | 5.414 |
| 5471002 / 17 | −9.858 | −10.895 | −11.206 | −7.650 |

The fixed column divides the raw joint550 margin by the earlier residual scale, 1.08222 for 5411503 or 1.04171 for 5350501. [Attribution](attribution550.py) held the original means fixed. Adding only remaining gain covariance yielded −0.612 on 5481006. Propagating only current training noise yielded +5.197. Including both gave +5.906 and adding training-to-scoring noise correlation gave +5.916. This sign change was driven mainly by modeling the reused training noise. On 5471002 the latter weighting failed even with clean target training, at −5.054. The [shared covariance](symmetric550.py) column uses the average of the two residual covariances for both words. Using either candidate's precision for both, or averaging the precisions, preserved all three signs. An individual log determinant cannot explain the failures.

## Independent innovations at fixed propagation

[Conditional sign risk](risk550.py) freezes the split, omission, pair and earlier noisy agreement. Each of four new training streams per pair supplies fitted means for both fixed and shared covariance scoring. For common precision P the score difference is affine in the scoring noise. Project P times the waveform difference through the real filter adjoint. Divide the noiseless half-margin by the white-input standard deviation of that projection, then evaluate the negative standard normal tail. Check each projection against a disjoint real filtered scoring stream and a direct difference of quadratic costs.

| Pair | Training IDs | Scoring checks | Mean sign error, fixed | Mean sign error, shared | Improved |
|---|---|---|---:|---:|---:|
| Five-bit | 5501001–04 | 5501005–08 | 0.02883% | 0.03010% | 2/4 |
| One-bit | 5501011–14 | 5501015–18 | 0.82234% | 0.64897% | 2/4 |
| Control | 5501021–24 | 5501025–28 | 1.13200% | 1.40205% | 1/4 |

Only five of twelve training draws improved. These are calculated probabilities for independent scoring noise given selected alternatives on two archived fades. They cannot estimate acquisition, list selection, end-to-end delivery rates or performance on other fades.

## Did the rival adapt to the transmitted word?

[Counterfactual training](adaptation550.py) keeps the shared covariance, identical received samples and noisy preceding agreement. Generate exact synthetic signals for the two alternatives. Fit each to its own noiseless signal, then fit both on the clean transmitted signal, then both on actual observations.

| Pair | Exact templates | Each fitted to itself | Both fitted to clean target | Both fitted to noisy target |
|---|---:|---:|---:|---:|
| Five-bit | 13.244 | 11.369 | 8.819 | 4.601 |
| One-bit | 6.410 | 6.894 | 6.850 | 5.414 |
| Control | 6.629 | −4.758 | −1.738 | −7.650 |

On the control, the first fitting step already reversed the sign. Its clean margin dropped from 45.193 to 33.418 while the scoring noise contribution shifted only from −38.564 to −38.177. Training the rival on the clean transmitted waveform actually increased its cost by 3.020. Reject adaptation to the competing waveform as a necessary cause of this reversal.

## Can the model represent the control waveform?

[Projection test](projection550.py) fits each clean alternative directly on the evaluation samples under the same pooled weighting. The unregularized least-squares projection uses a relative singular-value cutoff of 1e−10 and retained rank 20 of 24. This deliberately uses known simulated waveforms and evaluation rows to bound representation error. All other guards remain mandatory for receiver work.

On the five-bit and one-bit probes, normalized squared projection errors stayed below 0.620 per waveform. On 5471002, errors were 49.758 and 51.108. The observed control margin went from +6.629 for the exact signals to −6.407 after projection, −6.261 with ridge, −5.261 with history and −4.758 with the ordinary guarded fit on each clean alternative. The failure occurs before adding regularization, earlier observations or target training noise. The corresponding free projection margins stayed positive at +13.362 and +7.884 on the other two probes.

[Geometry test](geometry550.py) uses early timing, odd training and interval 17 removed on 5471002. Hold the covariance and rotation fixed. Minimize squared error against the exact clean nominee only, profiling quadratic gains. Transfer that phase and delay to the rival, then apply the same rank-limited projection to both. An initial whole-word spline differed from the actual digit bank by up to 4.62e−8 at the boundaries. The final calculation reproduces the finite support of each digit and checks agreement before optimization.

| Geometry | Phase, samples | Signed lag, samples | Nominee squared error | Observed margin |
|---|---:|---:|---:|---:|
| Two earlier words pooled | +0.869 | −10.343 | 49.758 | −6.407 |
| Most recent word | +0.574 | −10.014 | 24.507 | −4.148 |
| Oracle phase only | −0.530 | −10.343 | 0.897 | +5.903 |
| Oracle lag only | +0.869 | −8.696 | 21.742 | −0.112 |
| Oracle phase and lag | −0.373 | −9.976 | 0.178 | +6.740 |

Sample units refer to 9,600 Hz input. The phase values are corrections relative to each timing grid. Phase error alone can explain the negative projection margin in this model. Resolving phase without access to the clean signal is a separate requirement.

## Receiver-only timing forecast

[One-step forecast](forecast550.py) takes twice the most recent agreed phase minus the previous phase. Hold the most recent lag fixed, use its measured phase on the earlier word and apply the forecast to the target. Use the same original split checks as challenge549. The forecast for 5350501 B4 was −0.305 input samples with lag −10.014. This was close to the synthetic joint optimum. Against the 12-bit control rival the intact split still failed three times, with 90 deletion and 71 refit failures. The eight-bit rival also won one deletion. On 5411503 B5 the estimate was +0.741 with lag −18.855. The five-bit rival won four deletions and five refits. The remaining signal probes passed the shortlist and noise abstained. Reject the forecast as a standalone recovery rule.

[Combined test](combined550.py) paired the forecast with the joint predictors. At 5481006 omission 23 the scaled fixed margin of −2.586 became +6.060 with propagated covariance and +6.585 with conditional prediction. At 5481007 omission 30 all three stayed positive. The control's intact early split stayed negative (−0.191, −1.895, −2.826). Refits removing 17, 10 and 12 all failed with both predictors. Reject the combination. The intact failure precedes deletion, so the earlier exact-template losses on omissions 10 and 12 cannot fully explain this control.

## Reproduce

Use the private [549 prerequisites](margin549-results.md) at 3f40215f842ac087a16de901d1e124d968e06bc3 and the scripts through 1a573c8542404b499a76b8ad8152158cb01553fc on sindri/dsp-research. Set PYTHONPATH to the absolute tests/wid0_integrity directory and run from the private synthetic trace workspace. Factor 2 SHORT, dual equal power, 0.5 Hz spread, −3 dB in 3 kHz, 450–2550 Hz passband. Fixed locks 5411503 B5 at 2 ms and 5350501 B4 at 1 ms both use +75 Hz and +20 ppm. The former uses nominal 5481005–08 noise, the latter +2 dB stress 5471002. The 5411502 B4 prefix at 2 ms, −75 Hz and −20 ppm precedes noise-only 5472003. Preserve those levels in the paired noise checks.

Linux x86_64 Xeon Platinum 8573C, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. Inherited probes use GCC 14.2.0 C++17 -O2 -static -pthread -ffp-contract=off. SHA256 of the C-locale sha256sum output for *550.py is ad3482ce4e6d4c00026fb685f4b53d76074aaf86e0dc9505eac4b5932bef7271. The interval loop used 15.29 process CPU seconds and eight joint comparisons used 31.33 excluding fixture setup. Dense checks are for diagnosis. Keep raw samples, grids and logs outside Git.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
for step in predictive joint attribution symmetric risk adaptation projection geometry forecast combined
do
    python -m "${step}550"
done
```

## Handoff

Start with the intact early split on 5471002, 5350501 B4, odd training. Freeze the 12-bit rival and forecast550 geometry. At the same rotation and shared weighting, exchange the two candidates' gain trajectories between waveform designs. Decompose the fitted pair into midpoint and difference and replace each in turn with its clean replay equivalent. Measure whether the center bias or the direction of the difference accounts for the reversal. Repeat on 17, 10 and 12, then 5481006 late even without 23 and 5481007 center even without 30. Require a receiver-only predictor and the full original guards across all rivals before new paired message controls. No suffix training.

The [controller](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) reports 709 accepted tasks per architecture and 59 unexplained differences in 144 shared cases. Summing [the 240 cells](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) yields 10,368 ARM and 10,352 x86 primary pairs, 62 and 46 gains, one ARM exact loss to wrong, zero noise accepts in 192. Keep L rejected. Independent receipt, resource and bridge checks still need the private exports. Verify both digests and run pool_gate.py before interpreting any fleet result.
