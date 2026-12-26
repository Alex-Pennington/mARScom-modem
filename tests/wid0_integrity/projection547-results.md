# WID 0 gain training and joint Walsh scores

December 25, 2026. Keep the factor-2 receiver and all existing guards. Close this screen. Training noise displaced the correct candidate on 5464003. Two preceding words restored list coverage, but the original candidate families still lacked the word. Joint digit scores gave two apparent improvements over max-log in six fresh comparisons. Neither met the support requirement. An additional noise-only control survived single-score deletion. No decoder, delivery or pool change.

## What displaced the correct word?

Start at [6ec6b742](transfer546-results.md). Use 5464003 on 5410501 B4 and the successful weighted control 5464002 on 5350501 B4, each with 2 dB extra noise. These synthetic 40-bit words share nominal −3 dB, 1 ms equal-power two-path fading, 0.5 Hz spread, 450–2550 Hz edges, +75 Hz offset and +20 ppm. Hold each archived lock, preceding decisions, target waveform, test noise and original preamble lag of −9.75 samples at 9600 Hz fixed. Synthetic labels serve only for evaluation and oracle fits.

[Projection](projection547.py) constructs the exact simulated mean and four centered responses per interval by changing one Walsh digit at a time with fixed transmit scaling. Recombination must recover the original clean samples. The oracle minimizes mean waveform error plus one quarter of the summed centered response errors under independent uniform digits. Fit two complex paths with constant, linear or quadratic time dependence. Compare with common-component training on the exact mean, clean modulated waveform and observed noisy waveform. Exclude each test interval and guard in those three fits. Freeze the score divisor at the corresponding noisy fit. Omit each single digit score with the gain fit fixed.

The table shows 5464003 with interval whitening. The residual is squared error relative to the energy of the centered templates. Rank counts all better closed paths under the bit-additive max-log score, plus one. Deletions count how often the correct word still wins after dropping one interval.

| Gain model and training | Residual | Rank | Winner bit errors | Wins in 40 deletions |
|---|---:|---:|---:|---:|
| Constant, oracle | 34.46% | 118 | 21 | 0 |
| Constant, noisy | 58.31% | 792 | 20 | 0 |
| Linear, oracle | 8.25% | 1 | 0 | 39 |
| Linear, exact mean | 9.99% | 1 | 0 | 39 |
| Linear, clean modulated | 10.84% | 1 | 0 | 39 |
| Linear, noisy | 49.37% | 158 | 17 | 1 |
| Quadratic, oracle | 1.16% | 1 | 0 | 40 |
| Quadratic, clean modulated | 2.39% | 1 | 0 | 40 |
| Quadratic, noisy | 42.94% | 19 | 18 | 0 |

With weighted linear gains the truth led the two original rivals by 78.600 and 57.162 max-log units after clean training. The leads fell to −9.222 and −13.457 after noisy training. On 5464002 the same leads stayed positive at 86.253 and 34.564, with 40/40 wins. Without whitening, noisy linear training ranked truth 167th on 5464003 and 117th on 5464002. [Independent checks](verify547.py) used a separate list search with up to 64 paths per starting state. Every truncated list ended below truth. Twelve direct masks also confirmed the nested refits.

[Coefficient and timing tests](isolate547.py) replace only the fitted intercept or slope perturbation while scoring identical noisy samples. On 5464003 the weighted intercept alone gave rank 1 and 28 deletion wins, slope alone rank 3 and one win, both rank 158 and one win. Removing the variance scaling still gave rank 155. Using simulated +75 Hz and −10 samples together reduced the linear oracle residual to 0.325% but left the noisy weighted rank at 133. On the control the unweighted oracle failed at all four carrier and lag combinations while the weighted oracle won all 40 deletions throughout. Reject carrier correction or gain order alone as a remedy.

## Candidate admission versus scoring

[Gaussian fading prior](kernel547.py) uses 12 features per path approximating the covariance for 0.5 Hz two-sigma spread. A previous agreed word sets the noise-to-gain power ratio. All target predictions exclude the tested interval and guard. With the original 74.2976 Hz carrier, adding the preceding samples to the target fit moved truth from rank 17 to beyond 10,000 on 5464003. [Estimating carrier across two preceding agreed words](history547.py) chose 75.0476 Hz, moved truth to rank 4 and cut the centered residual from 64.49% to 31.41%. The control stayed first. This is a receiver-derived history estimate conditional on archived agreement.

[Support](support547.py) kept all eight prior lists and added three width-two lists. On 5464003 the prior lists missed truth, and all three new lists contained it. At every timing the max-log winner had 21 errors while joint four-way scoring selected truth. Against that rival the center lead was −4.4004 for max-log, +13.7318 for the two main effects and +9.0020 with their interaction. The joint choice failed single-score deletion. The 597-word union also split the three original predictors. On 5464002 the 667-word union passed the selector. Across the original five deliveries, both split directions at all timings agreed with the error change on 4806902 and 5350501 only. They failed on 5410501 and 5411503. B1 on 5420505 lacked two earlier words. Keep the split and eligibility rules.

## Fresh fixed-entry controls

[Digit comparison](digit547.py) froze at 2e7bbac7398205237163779c9bbfee8f02e32231. Draws 5471001–06 used 5350501 B4, 5410501 B4 and 5411503 B5 in pairs. Each used the same extra-noise waveform in both arms and its own null. A stable choice must win at all three timings over the same union after every single score omission with margin above 1e−7.

- Max-log produced two stable exact words and joint scoring four. Both had zero stable wrong words and zero of six stable null words. Both gains were confirmations of correct but fragile max-log winners. Neither arm recovered the last two draws. These six pairs cost 7.01 CPU seconds combined for the two test calls per pair, excluding grid construction and history.
- [Original-family comparison](incremental547.py) found that 5471001 and 5471003 lacked native support, and 5471004 lacked translated support. Only 5471002 had both, and the existing weighted selector already picked it. All four correct joint words survived the added gain refits. Zero incremental supported picks.
- [Missing-list audit](omission547.py) covers two independent noise draws on **one** fixed fade. On 5471005 and 5471006 even inserting truth for evaluation left its joint score 2.694 and 15.937 below the best listed rival. With exact simulated templates those margins became +24.692 and +7.419, while max-log still ranked truth 25th and 2,685th. These comparisons use the generated union.

[Disjoint propagation controls](controls547.py) froze at 2bba156394e3d80f08b9a28584659c6a2d96e816. B4 draws 5472001–03 on 5370502, 5390503 and 5411502 used nominal and +2 dB noise on the same draw and a matched null. The fourth lock 5411504 had zero lag and abstained before drawing. Both arms had six stable exact signal words from three draws. Max-log had zero stable nulls and joint scoring had one of three. This fails the screen. These are word probes after an existing prefix, with no EOM decision.

[Nested refits](null547.py) on 5472003 found a 913-word union. The noise-only center winner led at all timings but appeared in neither original family. Removing an interval and its guard from every gain fit in addition to removing its score produced 1, 2 and 2 reversals at center, early and late timing. The common component predicted noise worse than zero in all fits. Two fresh paired draws 5473001–02 on the same lock also exposed reversals on noise. All three signal controls had zero errors and zero reversals. These are conditional checks on one propagation realization.

## Reproduction and next decision

Use the [546 prerequisites](transfer546-results.md) and code through 7717cd8cd6a890811ba93e43953d9eb79ee0b348 on sindri/dsp-research. Run from the private trace workspace with the absolute tests/wid0_integrity directory on PYTHONPATH. Use the archived stock grids, preamble records and clock537, channel538, delivered538 and channel542 probes. The x86_64 environment used Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and the factor-2 C++17 probes built with GCC 14.2.0, -O2 -static -pthread -ffp-contract=off. Keep generated arrays and traces private.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
for step in projection isolate kernel history support digit controls omission null incremental verify
do
    python -m "${step}547"
done
```

GNU sha256sum over the C-locale sorted sha256sum output of *547.py gives 81e5dd99f485ed97024bfcf6b4d1c7ceda057bf7bd34545528de5ddcafe87d60. Projection output after residuals gives rank (10001 means above 10000), winner errors, deletion wins, two max-log margins, then two digit margins. Control rival two is the weighted runner-up because the leader is correct.

**Next experiment.** On the frozen 5471003 native miss and 5471004 translated miss, use 5471002 as the positive control and 5472003 noise as the negative control. For each original family and timing measure truth rank within its closing state. Hold the observed grid fixed and cross the native versus translated pulse bank with the original quadratic versus guarded history gain trajectory. Compare max-log pruning with full digit scores before and after pruning. Test whether one trajectory explains both missing supports without admitting noise or losing the control. Require both original families, all split directions, score deletions, refits, native veto, preamble, full-word, suffix and natural EOM protections. Never use labels for selection or train on the suffix.

**Pool priority.** The [controller report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) and [published counts](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) still support rejection under the frozen design. Private exports remain unavailable. Verify the task digests and bridge first with pool_gate.py when both arrive.
