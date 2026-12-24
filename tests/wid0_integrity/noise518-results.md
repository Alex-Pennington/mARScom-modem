# WID 0 SHORT · when bit confirmation discards a correct word

December 23, 2026. **Keep factor 2.** The native bit check vetoed both a 22-bit repair and a harmful four-bit increase. A direct Walsh comparison with single-interval omissions separated those cases retrospectively and recovered a second word on new noise with the same fade and payload. No disjoint gain for either frozen primary. Keep the symbol comparison experimental. All edits were offline, at an unchanged explicit EOM of 360 bits.

## Does the receiver lock explain residual noise correlation?

[Lock transfer](noise518.py) uses 2,496 complex samples per noise draw. Generate unit Gaussian inputs on stream 1 through the native simulated bandpass and baseband filters. Use seeds 5180001–08 to fit and 5180009–16 to test, using the same draws across locks. Verify the two captured block 7 locks against the native noisy and clean grids to within 1e−10. Reconstruct the old block 4 lock from synthetic noise 5120001 by fitting squared magnitudes over nearby integer starts and estimating the phase slope, with complex replay error below 1e−8. This uses simulation truth for attribution only.

| Noise ID | Start / Hz | Raw RMS | Old fit | Old fraction at target slice and Hz | Matched fit |
|---|---|---:|---:|---:|---:|
| 5153008 | 44710.438113 / −75.284789 | .216886 | .159716 | .160012 | .160052 |
| 5156006 | 44709.982750 / −74.813576 | .213692 | .159990 | .160887 | .159255 |

RMS is the root mean square magnitude of normalized autocorrelation at lags 1–12. Relative covariance error over lags 0–12 moved from .04154 to .05198 and .05268 to .05142. Matching the fractional part cannot explain most of the residual.

[Impulse prediction](cov518.py) interpolates the native impulse at each phase, autocorrelates at even lags and applies only the post-interpolation derotation. The common input mixer phase cancels. An initial extra carrier rotation failed the covariance check. On separate seeds 5180017–24 the corrected prediction had relative errors .03346 and .03302. Across orders 12 and 32 and loads .001 and zero, predicted steady-state RMS was within .0004 of measurement after discarding startup. At order 12 removing the load lowered RMS from .15893 / .15798 to .09965 / .09156 and increased final filter norms from 19.3 / 19.2 to 314 / 235. Order 32 without loading reached .06840 / .06848 at norms 1864 / 1531. These are filter measurements on unit noise.

[Crossed gain and evaluation test](factor518.py) fixed the original top 16 at each of two neighboring timing predictions. Four origins of guarded four-interval folds gave eight decisions per block. Swap gain estimates separately from evaluation weights, predictive precision and scale. With the order-12 loaded model on 5153008 block 7, the correct word won twice under raw scoring, twice with either swap alone and once with both. Without loading, either swap or both always selected raw rank three with 18 errors. On 5163008, changing gains alone preserved the repair, changing evaluation alone produced zero or five errors and changing both gave 12 or 20. On 5173004 the repair survived. On 5156006 even loaded scoring favored an 11-error replacement of exact stock, vetoed by native evidence. Without loading, both swaps together worsened historical 4790011 from 16 to 22 errors in all eight decisions with positive native evidence (+.000308). On 4793197 they gave 19 or 20 instead of 15. All three exposed exact controls retained the exact winner under loading. Each had at least one wrong winner without loading. Reject stronger whitening.

[Pulse support](pad518.py) and [receiver response](pulse518.py) separately test full-data least squares (LS). On 5153008 at midpoint, retaining tails before filtering reduced clean reference residual energy under unloaded whitening from 63.63% to 21.83%. Modeling the receive frequency shift and interpolation at 9600 Hz reduced it to 20.36%. The resulting noisy winner still had 20 errors. At 5163008 midpoint preserving tails changed 12 errors to zero, but 4790011 ended with 28. Better waveform fit alone was insufficient.

## Regularization check

For the harmful raw leader over the correct runner-up on 5153008 block 7, positive values favor the leader. Divide all costs by observation energy. Ridge residual and penalty sum to the original lead within 1e−10 before rounding.

| Timing | LS lead | Ridge residual lead | Penalty advantage | Total ridge lead |
|---|---:|---:|---:|---:|
| Midpoint | +.00006450 | +.00033020 | +.00042469 | +.00075489 |
| Previous | −.00005892 | +.00018848 | +.00039235 | +.00058083 |

[Ridge sensitivity](ridge518.py) requires a common raw winner, positive proposal-trained native bit evidence and the same winner with unpenalized three-mode LS within each raw top 16. It suppressed the 18 → 20 deterioration, leaving 18 errors. The bit check protected 5156006 and both historical regressions. Seven previously exposed exact repairs passed, including 5163008 blocks 6–7 and 5173004 block 7. The three exact controls chose stock. The partial 26 → 18 improvement on 5138004 was still vetoed.

## Frozen checks and attribution

Both tests use [gate516.py](gate516.py) with first/refined disagreement, nonweak interior blocks 1–8 and available zero-delay lists. Stock must re-encode and match delivered bytes. Keep missing and other endpoints unchanged. Reject any exact loss, new wrong, block deterioration or null delivery. Require a disjoint exact gain. Choose the two nearest of 160 independent simulated magnitude profiles per group before generating audio. Triples give payload / fade / noise. Each disjoint signal has a filtered noise-only control using payload seed stream 1. Conditional cases reuse known payload and fade with new noise and stay outside primary totals.

[First freeze 4441565](trial518.py) compared stock, raw agreement, adding native bit confirmation and adding LS stability as primary.

- 5151006 block 6 at −1 dB matched 5182006 / 5181023 / 5183001 and 5182157 / 5181021 / 5183002.
- 5151157 blocks 6–7 at +2 dB matched 5182171 / 5181235 / 5183003 and 5182249 / 5181168 / 5183004.
- 5135113 block 8 at +2 dB matched 5182388 / 5181429 / 5183005 and 5182397 / 5181405 / 5183006.

Stock, bit and primary exact / wrong / missing were **0 / 2 / 4**. Raw agreement gave **1 / 1 / 4** but increased errors from 19 to 23 on 5183005 while removing all 22 on 5183001. Reject raw agreement. Both edits passed LS and failed bit confirmation. Six nulls were missing. Conditional 5152182 / 5151006 / 5183007 at −1 dB was missing. All edit arms removed 19 errors from 5152585 / 5151157 / 5183008 at +3 dB. All retained exact 5172141 / 5171190 / 5183009 at +2 dB.

[Joint evidence](pair518.py) compares the two candidate dibits directly at each Walsh interval. Hold timing, native finger masks and the proposal-trained triangular ±8 leave-one-out gain fixed for both words. Sum the difference in real coherent correlations and divide by the sum of the four-way ranges. The original bit score instead takes maxima within each bit partition and normalizes by the total absolute soft evidence. Signs can be compared across scores, magnitudes have different denominators. Remove one interval at a time from evaluation, gain training with renormalization, or both. Indices start at zero.

| Noise / block | Stock → proposed errors | Bit | Joint | Min evaluation | Min training | Min both |
|---|---:|---:|---:|---:|---:|---:|
| 5183001 / 6 | 22 → 0 | −.036433 | +.076554 | +.051799 | +.074639 | +.052938 |
| 5183005 / 8 | 19 → 23 | −.052797 | +.013106 | −.030315 | +.009102 | −.029245 |
| 5153008 / 7 | 18 → 20 | +.015859 | +.021663 | +.013223 | +.018313 | +.012909 |
| 5156006 / 7 | 0 → 11 | −.040126 | −.024292 | −.031299 | −.025698 | −.032300 |

The two new disagreements had no extra fingers. Restricting gain training to intervals where the two words agree retained the negative bit and positive joint signs on both. Interval 28 alone supplied +.043422 to the harmful 5183005 proposal. Removing it from evaluation reversed the sign. Training omissions alone never reversed it. LS still matters because 5153008 survived all single omissions. In retrospective review, coupling LS to the three joint checks preserved all seven previous repairs and rejected both historical regressions.

[Second freeze 90bb093](confirm518.py) required agreement and LS stability, then positive joint evidence, then stability under all 120 omissions as primary. The earlier bit veto was logged independently.

- 5181023 block 6 at −1 dB matched 5185107 / 5184031 / 5186001 and 5185131 / 5184103 / 5186002.
- 5181429 block 8 at +2 dB matched 5185226 / 5184266 / 5186003 and 5185276 / 5184305 / 5186004.

Every arm scored **3 / 0 / 1**. Two blocks reached scoring and chose stock. Zero edits or null deliveries on the four pairs. No wrong delivery to repair. On conditional 5182006 / 5181023 / 5186005 at −1 dB the bit check vetoed an exact 18-bit repair (−.009888). All three new arms made that repair. Joint margin +.048791, minimum +.014576, LS margins +.003861 and +.004031. Conditional 5182388 / 5181429 / 5186006 at +2 dB was missing. Do not count reused fades as independent evidence or credit the omission test with an incremental gain.

[Projection audit](project518.py) grouped disagreements by the best local dibit. On 5183001, proposal, stock and neither won 7, 8 and 4 intervals respectively. Their bit contributions were +.068367, −.095635 and −.009165. Direct contributions were +.094020, −.046419 and +.028953. Even excluding third winners, the reversal persists. At fixed training, removing any two evaluation intervals left all 780 comparisons positive on 5183001 and 5186005. On 5183005, 43 turned nonpositive. However a two-deletion veto would also discard the 23-bit repair on 5143002 in two comparisons while missing the harmful 5153008 edit in all 780. Reject this tightening.

## Reproduction and handoff

Start with the [517 setup](predict517-results.md) at 25897fe9f2b0e3d7cefa0b3d2cc013eef8298c02 and scripts through 5a79fa5f4cdfd3aaa0b4421cfa343c0c58831446. Use private scratch with the prior native516, trace515, replay512 and earlier fixtures, with the test directory on PYTHONPATH. Use new directories for capture and skip existing trials. Linux x86_64, GCC 14.2.0 C++17 -O2, Python 3.12.16, NumPy 2.3.5. Synthetic 360-bit WID 0 SHORT, three preamble frames, 9600 Hz, −75 Hz, −20 ppm, 0.5 Hz two-sigma Gaussian single path and eighth-order 300–2700 Hz filter. SNR referenced to 3000 Hz before filtering. Keep raw captures outside Git.

```sh
set -e
export OPENBLAS_NUM_THREADS=1
for name in noise518 cov518 factor518 pad518 pulse518 ridge518 trial518 pair518 confirm518 project518
do
    python3 "$PYTHONPATH/$name.py"
done
```

Stock CPU across 15 and 10 inputs was 13.741 and 8.604 s. Extra list capture CPU was 6.237 and 4.728 s. Selector thread CPU for four and three exposed blocks was 2.462 and 1.697 s. Single ordered diagnostic timings exclude native correlation capture and builds. Child RSS includes parent allocations. No independent peak memory or deployment cost estimate.

**Next experiment.** Test whether the Walsh comparison favors its own training word. Start with 5183001 and 5186005 block 6, 5183005 block 8 and 5153008 block 7. At fixed timing and finger masks, score each word with its own leave-one-out gain. Compare the difference of the two squared prediction errors against proposal-only and stock-only scoring. Separate the correlation term from the gain-energy term. Repeat the single training, evaluation and joint omissions. Check 5156006, 5143002, 5163008, 5173004, the historical regressions and exposed exact controls before freezing any survivor. Retain the LS veto as a separate arm. Require a fully disjoint gain with paired nulls and reject exact loss, newly wrong delivery, block deterioration or null acceptance. Keep large panels on Sindri.

**Pool dependency.** [PR #37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37) merged at 54bc5aa50022c6ae585dfbeae5081875f9fc6aae. The [controller record](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-7948546509) records ARM64 1797937986617265973-6dc3cc6b7c90 and x86_64 1797937986260701209-0c1c1c0382b5. [#34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34) covers a different replay. Private endpoint exports remain unavailable. Prioritize [pool_gate.py](pool_gate.py) on verified exports under [the frozen design](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md). Check receipts and digests for 709 tasks per target and 144 bridge comparisons before analysis of 20,720 fresh primary pairs. Exclude smoke, bridge and x86 pilot. Verify gains, losses, newly wrong deliveries, noise, CPU, elapsed time and memory separately from controller reporting.
