# WID 0 fractional timing, secondary lag and within-word drift

December 26, 2026. Start at [dbce27f](https://github.com/Alex-Pennington/mARScom-modem/commit/dbce27f38722ed95f26b0c75569587c3384d56a5). Keep factor 2, all acquisition and EOM protections, and no suffix training. Reject the tested timing forecasts as delivery rules. The waveform sensitivity is verified on fixed conditional locks; it is not a modem delivery improvement or a new-message validation.

## Frozen comparison

Reuse the 689-member union on 5471002 (5350501 block 4, +2 dB noise stress, early timing, odd training, omit digit 10 with nested refit). Nominee vs seven-bit challenger at zero-based index 280. Freeze the rotation, covariance of the half history/half target prediction and retained scoring rows, as in [551](midpoint551-results.md). Positive margin favors the nominee, verified to match the transmitted word. The four retrospective substitutions in the projection diagnostic hold the same noisy observation fixed. They are fitted pair, exact midpoint only, exact difference only and both exact. No labels enter a receiver estimate.

[Tangent attribution](tangent552.py) profiles a single shared complex gain trajectory for the two exact simulator alternatives, truncating singular values below 1e-10 of the largest. Project phase and signed secondary delay derivatives orthogonal to the gain design. Check finite differences against independent cubic-pulse regeneration and check orthogonality. Fit real offsets against pair or difference residual and compare direct regenerated margins under the frozen weight.

| Seven-bit pair fitted to clean signals | phase offset, input samples | lag offset, input samples | squared whitened pair residual | squared difference residual | fitted margin |
|---|---:|---:|---:|---:|---:|
| Original model | 0 | 0 | 0.803202 | 0.166124 | -0.572540 |
| Pair-profile phase only | -0.082560 | 0 | 0.378536 | 0.075193 | +0.499434 |
| Pair-profile lag only | 0 | +0.102253 | 0.529117 | 0.130959 | +0.339872 |
| Pair-profile both | -0.070083 | +0.028262 | 0.366954 | 0.078319 | +0.578943 |
| Difference-profile both | -0.082492 | -0.004976 | 0.383453 | 0.075170 | +0.455996 |

Exact clean-signal templates give +0.727702. These fits use both clean counterfactuals with a common gain, not available to the receiver. At 9600 Hz the first phase offset is about -8.6 microseconds. Phase explains more of this residual than lag alone; the two are coupled. On the 12-bit control without digit 12, both exact signals give -0.019723 under this weighting. The pair-profile correction gave +0.08547 and the difference-profile correction -0.16065. Do not confuse improving template mismatch with guaranteeing the correct decision.

## Transfer to receiver estimates

[Clock estimator](clock552.py) fits one shared signed delay, a linear phase sequence and independent per-word quadratic gains on the three earlier agreeing words. Use guarded interior rows, covariance whitening and bounded variable projection. Fit on the oldest two separately as an extrapolation check. No target or suffix samples enter this fit. On lock 5350501 the original forecast was phase -0.305037, lag -10.014339. The three-word fit gave -0.322080, -10.095085. The oldest-two forecast gave -0.720142, -10.179458. On 5411503 the original was +0.740947, -18.855050; the three-word fit was +0.484965, -19.057418; oldest two +0.258815, -19.094799. The disagreement is a warning against treating these offsets as established channel estimates.

[Transfer](transfer552.py) rebuilds digit templates, earlier prior, scale and actual noisy guarded gain fits. Compare the old-decision score to new prediction under frozen covariance and new matched covariance. Seven-bit nested omission 10: -2.183104 original, -2.506126 new/frozen, -2.383068 new/matched. Controls tested include seven-bit intact, omissions 12 and 17; 12-bit omissions 12 (early and center) and 17; 5481005/6/7. All remained positive across the new matched scores, but the challenge remained negative. Reject.

## Within-word clock slope

[Warp diagnostic](warp552.py) adds an affine phase slope inside the word, with derivative checked by direct regeneration. Profile the same common gain on the retrospective pair. On 5350501 the seven-bit fit gave phase -0.3832704, delay -10.0101635 and drift -0.1059536 input samples per 5120-sample word. Squared pair error fell to 0.317622, difference error to 0.070969, and margin was +0.594606. The 12-bit fit without 12 gave -0.1051099 samples/word. At 5411503 the 28-, 5- and one-bit controls gave -0.0951341, -0.0975808 and -0.0966424 respectively. The imposed +20 ppm corresponds to -0.1024 samples per word in this convention, compatible with these estimates. This verifies a missing within-word timing term in the approximated template, not a usable receiver correction.

[Affine forecast](drift552.py) uses the same prior three agreeing words to estimate four parameters including a common slope within each word. On 5350501 the fitted phase, lag and drift were -0.3282218, -10.0952820 and -0.1565417; oldest two -0.7186806, -10.1829261, -0.2072803. On 5411503 they were +0.4594732, -19.0594922, -0.1907722; oldest two +0.2730491, -19.0905782, -0.152235. Compare the actual guarded fits with new matched covariance and the retrospective exact-geometry offsets from the warp fit with the old prior and frozen covariance ([drift transfer](drift_transfer552.py)). The latter is an optimistic isolation arm, not an available receiver estimate or a bound on arbitrary priors.

| Draw, comparison | Original | Affine forecast + matched weight | Exact geometry + old prior and weight |
|---|---:|---:|---:|
| 5471002 7-bit early odd omit 10 | -2.183104 | -2.326832 | -1.029785 |
| 5471002 7-bit intact | +3.233990 | +3.005071 | +4.437138 |
| 5471002 12-bit omit 12 | +1.318448 | +1.338489 | +2.331667 |
| 5471002 12-bit omit 17 | +6.561101 | +6.505038 | +7.686830 |
| 5481005 28-bit early even omit 2 | +0.062701 | +0.461456 | +0.069140 |
| 5481006 5-bit late even omit 23 | +4.394090 | +4.181217 | +3.734794 |
| 5481007 1-bit center even omit 30 | +5.689581 | +4.356568 | +3.775769 |

No candidate meets the original seven-bit nested guard. Exact-geometry transfer does improve the negative margin but cannot isolate every interaction between prior gain, training noise and scoring. The forecast cannot reliably recover even that correction.

## Post-fading filter and gain change

[Filter moment diagnostic](moment552.py) tests a separate representation assumption: time-varying gain applied after the combined pulse vs gain evaluated before the post-fading audio/RX filter. Compute first and second moments of the post-fading impulse with respect to the matched sample; verify original pulse identity and explicit convolution against the moment construction. Use first/second derivatives of the existing fading features, frozen weighting and clean-geometry offsets only. Fit shared gains on both exact alternatives. All retain rank 20.

| Pair, removed digit | Model order | Squared pair error | Squared difference error | Fitted margin |
|---|---:|---:|---:|---:|
| 7-bit, 10 | 0 | 0.3176222 | 0.0709685 | +0.5946055 |
| same | 1 | 0.3139291 | 0.0693291 | +0.5928119 |
| same | 2 | 0.3139559 | 0.0693317 | +0.5933145 |
| 12-bit, 12 | 0 | 0.3223637 | 0.0467488 | +0.1708845 |
| same | 1 | 0.3189556 | 0.0462788 | +0.1616431 |
| same | 2 | 0.3189774 | 0.0462815 | +0.1612679 |
| 12-bit, 17 | 0 | 0.3293442 | 0.0510848 | +4.4524681 |
| same | 2 | 0.3259925 | 0.0506009 | +4.4370282 |

First moment accounts for about 1.2% of remaining pair square error on the critical comparison, lowering its modeled margin slightly. The second adds no material improvement. The effect is small relative to the failed noisy margin; do not advance this Taylor correction to a fresh panel.

## Reproduction and next action

Reproduce earlier private fixtures with the commands and pins in the [551 checkpoint](midpoint551-results.md); use the same fixed locks with no acquisition changes. Only scripts and aggregated results are committed. Local x86 Python/NumPy/SciPy, one BLAS thread. No pool tasks, no new messages, no production defaults, no new null trial. Existing null 5472003 remains excluded upstream by unchanged support/common-evidence rules. Per probe process CPU was ~2.4–8.5 s for clean projection/warp, ~5–12 s for transfer including shared setup on the first probe, ~6–17 s for affine transfer, ~2.5–4.2 s cumulatively for each moment pair; these are offline Python diagnostic timings, not native decoder benchmarks.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1 LC_ALL=C
sha256sum *552.py | sha256sum
# Expected digest of per-file sha256 listing: d49da1dc715bfaa23e9f1fd4c538bc1f0c270ce0508732e55d67bfee2ec8a256
for step in tangent clock transfer warp drift drift_transfer moment
do
    python -m "${step}552"
done
```

Next: isolate the remaining waveform error from using a single analytic spline of the combined pulse rather than the actual sample-clock resampler and RX interpolation separately. On the same fixed 7-bit pair first verify the sample coordinates and real-mixer/SRRC linear-interpolation reconstruction (see lock538.py). Factor the exact simulator clock interpolation before the post-fading filter and native fractional RX interpolation after it, then separately add the real carrier image term. Use a single shared gain model on both clean counterfactuals, frozen 552 weight, and compare residual and difference error to 0.317622 / 0.070969; exact pair margin +0.727702. Check operator equivalence against direct impulse and word replay before transfer. If materially better, predict interpolation from observable earlier agreement/receiver timing only, refit history and actual training with matched covariance, and require a positive seven-bit nested omission 10 margin plus intact and old controls. No new message panel until full original stability and null protections pass. If the representation correction is insufficient, use the exact geometry fixed arm to separate prior gain error from actual training contamination and scoring noise under the same matched weighting; do not rerun the rejected global blends. Keep all original guards and use Sindri for any future large panel. Independent fleet acceptance remains blocked pending private verified exports.
