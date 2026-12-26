# WID 0 gain mixing and opposing deletion constraints

December 26, 2026. Keep factor 2 and every integrity guard. These are conditional word diagnostics. A wrong word can corrupt a payload even when the end marker survives. No new guarded delivery was demonstrated.

## What flipped the intact control?

[Midpoint experiment](midpoint551.py) uses the [550 forecast](predictive550-results.md), the frozen [549 shortlist](margin549-results.md), the same carrier rotation and the mean of the two propagated residual covariances times the history noise scale. For whitened prediction pair A and B, the margin is twice the real inner product of A−B with observation minus (A+B)/2. Positive favors the original nominee A. Check against squared costs and the factorial interaction. Only the retrospective columns use clean simulator waveforms. A deletion excludes that digit from scoring and, here, excludes the digit plus guard from the nested gain fit.

| Draw, timing, training, removed digit | Fitted | Clean midpoint only | Clean difference only | Both clean | Swap gains |
|---|---:|---:|---:|---:|---:|
| 5471002 early odd intact | −3.035 | +0.374 | −0.246 | +3.719 | +4.980 |
| Same without 17 | −6.496 | −1.918 | −0.598 | +3.668 | +3.016 |
| Same without 10 | −6.382 | −3.860 | −3.543 | −0.605 | −0.720 |
| Same without 12 | −8.560 | −4.527 | −4.628 | −1.241 | −0.124 |
| 5481006 late even without 23 | +4.815 | +8.735 | +12.108 | +13.214 | +21.903 |
| 5481007 center even without 30 | +5.693 | +5.262 | +5.661 | +6.328 | +3.841 |

On the intact control, exchanging only the midpoint fixed the sign. Both errors mattered. Holding the fitted difference fixed and removing the candidate-specific contribution to the midpoint gave +0.611. Holding the fitted midpoint fixed and removing that contribution from the difference gave −2.638. With noiseless scoring and the same noisy training, all four fitted control margins exceeded +31. The observations and fitting errors interact. Neither clean substitution alone sufficed without digit 17. Even exact templates lost without 10 or 12 under this weighting.

[Gain bounds](blend551.py) allow either design to use any convex combination of A's gain, B's gain and the gain fitted on their average waveform. Each trajectory has one coefficient across all samples and paths. Give the correct design the smallest possible residual norm and its rival the largest independently. Project onto each face, verify the supporting plane and maximize at vertices. Even these optimistic upper bounds were −0.611 without 10 and −0.077 without 12. Adding the neutral digit-average fit expands the bounds above zero, but using it directly yielded −11.047 and −10.918. This bound does not cover arbitrary time-varying gains.

## A common history fraction fails

[History projection](history551.py) uses the previous agreed word alone to predict both gains, holding the original pooled weight fixed. It passed six initial comparisons and a separate 24-constraint screen with overlap. With the eight-bit rival on 5471002, odd training, deleting digit 13 broke the history prediction at all three timings. With the 28-bit rival on 5481005, even training, it lost even intact at every timing.

For a global fraction t between 0 and 1, linearly interpolate from the two fitted predictions to the common history prediction. With fixed precision each margin is quadratic. [Delete each digit](deletion551.py) by a Schur complement and re-solve the critical principal submatrices directly. [Separate verification](conflict551.py) rebuilds both margins and the two nested refits. Require a margin over 1e−7.

| Constraint | Score deletion polynomial | Necessary t | With nested refit |
|---|---|---:|---:|
| 5471002, 12-bit, center odd, remove 12 | −8.240262 + 25.453116t − 5.320681t² | >0.349239 | >0.347843 |
| 5481005, 28-bit, early even, remove 2 | +11.806908 − 42.120176t + 17.276386t² | <0.323146 | <0.323146 |

Rounded roots. The required intervals are disjoint even considering the nested fits alone. Reject every such global fraction under the frozen pooled weight.

## Paired checks on independent noise

[Reciprocal test](reciprocal551.py) sends each fixed alternative through the same simulated propagation. For each pair, use the same four fresh innovations for training under the two transmissions and the same independent Gaussian scoring law. Refit using the actual transmitted alternative's noisy observations. Integrate the sign error with the real filter adjoint and verify against direct quadratic costs on four disjoint scoring innovations. History has no current-word training. Numbers are conditional percentages, averaged over the four training draws for the refit. No acquisition or list rebuild. The control and its deletion intentionally share innovations.

| Comparison | Training IDs | Scoring checks | Refit A / B | History A / B |
|---|---|---|---:|---:|
| 5471002 intact | 5511001–04 | 5511005–08 | 0.374 / 0.154 | 0.328 / 0.332 |
| Same without 12 | same | same | 0.552 / 0.225 | 0.615 / 0.585 |
| 5481006 without 23 | 5511011–14 | 5511015–18 | 0.061 / 0.023 | 0.368 / 0.475 |
| 5481007 without 30 | 5511021–24 | 5511025–28 | 1.849 / 0.533 | 1.483 / 1.425 |

History raised estimated error in six of eight comparisons, including all four B transmissions. These comparisons share locks and do not estimate population delivery rates. Noise-only 5472003 abstained upstream on original support and common evidence.

## Recompute the covariance for each predictor

[Matched weighting](matched551.py) applies the training map K with multiplier r, keeping the remaining 1−r of the history prediction. For each candidate use D = [I, −rK] on the stacked scoring and training rows, then average D(R + X C⁻¹ X*)D* across the two candidates and multiply by the previous scale. C is the regularized history normal. Recompute the precision after each deletion. The earlier quadratic argument applies only to constant weighting.

At r = 0.5 the conflicting score deletions gave +0.630953 and +0.062701, versus +3.156126 and −4.934084 with the same predictions under the frozen weight. The matched nested margins were +0.677148 and +0.062701. The [limited screen](screen551.py) passed 21 intact checks and 840 single-digit score deletions, including no-op deletions on unscored digits. This took 50.9 process CPU seconds after fixture generation. These checks cover selected directions and rivals. They do not establish 840 independent trials or full nested stability.

[Fresh paired check](paired551.py) holds the two conflicting score deletions fixed. Use 5511101–04 for training and 5511105–08 for scoring checks on 5471002, then 5511111–14 and 5511115–18 on 5481005. The estimated error fell in only 4 of 16 paired directional comparisons. On the 12-bit comparison, the A/B means rose from 0.581% / 0.575% to 0.629% / 0.635%. On the 28-bit comparison they rose from 0.0110% / 0.0073% to 0.0443% / 0.0327%. No inference about fleet or message rates.

## Reject the half blend on a new rival

[Search outside the shortlist](beyond551.py) ranks remaining union members by average history and target-trained digit evidence, zeroing the nominated digit solely to find a challenger. Test against the actual matched joint score and all single deletions. On 5481005 the 24-bit challenger survived as a weaker rival across three timings. On 5471002, early timing and odd training, withholding digit 12 for ranking exposed a seven-bit challenger at zero-based index 280 of 689. With it, A won intact by +3.234 and lost two score deletions. Removing digit 10 gave −2.126 by Schur complement and direct solve, and −2.183 with nested refit. Digit 12 itself gave +2.980.

[Replay](seven551.py) without digit 10 under the nested fit gave −3.198 training on the clean transmitted waveform and +31.290 scoring cleanly with noisy training. Even without current training noise, the sign was wrong. Replacing just the fitted midpoint with the exact midpoint gave −1.082 and replacing just the difference gave −1.023 under actual training. Replacing both gave +0.728. This is a conditional receiver failure with very little headroom.

[Representation diagnostic](basis551.py) projects both exact signals onto their gain designs on the retained scoring rows. This uses labels and is strictly retrospective. Keep the half-blend covariance and truncate singular values below 1e−10 of the largest. Independent fits had rank 20 and squared whitened errors 0.394 and 0.408. They gave −0.555. A shared coefficient fit gave −0.573. For the independent fits replacing only their midpoint gave −0.651 and replacing only their difference gave +0.809. Fitting each waveform on its own clean guarded training data gave −0.790. Direction error persists even with oracle access to the retained samples. This rules out training noise as a necessary cause. Least squares minimizes waveform error and does not bound the best attainable sign.

## Reproduce and continue

Start from [550](predictive550-results.md) at 9db9e7299acb15dbc742a6a54278ec3c4a79410f and use the twelve 551 scripts through 5445269dd6ffa3e1fc123a875a79c6e7e5bdfba8. Same private 549 trace prerequisites and probe build, with tests/wid0_integrity on PYTHONPATH. From the private trace workspace run the commands below. Linux x86_64, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, GCC 14.2.0. The C-locale digest of the twelve SHA256 lines is 57d99c08ba9b07a84d1df8d50d8f38bffabbcb6a1f7db172252f149ad51ba5cb. Keep all samples and logs private.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1 LC_ALL=C
sha256sum *551.py | sha256sum
for step in midpoint blend history reciprocal deletion matched conflict screen beyond paired seven basis
do
    python -m "${step}551"
done
```

Use factor 2 SHORT, dual equal power, −3 dB in 3 kHz, 450–2550 Hz, 0.5 Hz spread. Fixed locks 5350501 B4 (1 ms, +2 dB noise stress) and 5411503 B5 (2 ms, nominal) use +75 Hz and +20 ppm. Null 5472003 uses the 5411502 B4 prefix at 2 ms, −75 Hz and −20 ppm. No suffix training.

**Next diagnostic.** Keep the new seven-bit rival and the original 12-bit and 28-bit constraints. On 5471002 early odd nested omission 10 freeze the matched half covariance and carrier. Split the projected difference error into the components explained by fractional sample phase and second-path delay derivatives after projecting out shared gains. Check finite differences against direct pulse regeneration and compare noiseless and noisy projections. Fit offsets only from earlier agreement or guarded training for any receiver test. Check transfer to intact, 12 and 17, 5481005 early even without 2, 5481006 without 23 and 5481007 without 30. Reject on a single regression. Keep both families, all rivals, all timings, both directions, deletion and nested refits, upstream and natural EOM guards. No new message panel unless a receiver-only change survives.

[PR #37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) and [#39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) still provide controller aggregates. The 240 public cells reconcile to 20,720 primary pairs, 108 gains and one exact-to-wrong loss. Keep L rejected. Receipt-level checks of both 709-task exports, resource use, and the 59 reported discrepancies in 144 shared comparisons still require verified private exports. Run the frozen gate and payload audit when available. No new job or defaults change.
