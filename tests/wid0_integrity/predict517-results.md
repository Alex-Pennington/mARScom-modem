# WID 0 SHORT · one fresh repair and a fragile training boundary

December 23, 2026. **Keep factor 2.** The guarded score with proposal-trained confirmation fixed 21 wrong bits at EOM 360 on one disjoint signal. Full-data scoring identified the same repair. Four further disjoint signals produced no edits. On a known failure, moving the start of the held-out groups by one Walsh interval changed an exact repair into a harmful edit. Reject unconditional use, averaging over origins and the previous-block training extension. Keep the frozen rule as an experimental comparator only.

## Guard and predictive variance

[Predictive scoring](predict517.py) retains the 16 highest original-list raw scores separately at the midpoint and previous-block timing predictions. The appended reference is excluded. For each four-interval group among 40 Walsh intervals, fit the existing three complex channel modes to all other samples, with either zero or one neighboring interval on each side excluded from training. Use the full-list ridge penalty p. Given training design D and held-out design F, set P = DᴴD + pI and fit g = P⁻¹Dᴴy_train. Estimate one scale per fold from the smallest penalized training residual energy over the shortlist divided by training sample count. For held-out residual r, compare negative squared error divided by scale against −rᴴC⁻¹r/scale − log det C with C = I + FP⁻¹Fᴴ. Sum across groups. Positive gaps favor raw rank one over rank two. The list, timing and masks still depend on the full capture. This is a sensitivity test of gain fitting.

Across 14 previous blocks, two predictions, two guard choices, ten folds and 16 paths, 8,960 direct augmented least-squares refits with QR and singular-vector scoring reproduced the low-rank calculation to within 3.42 × 10⁻¹³. For payload 5152585, fade 5151157 at +3 dB, block 7, the following are rank-one minus rank-two scores.

| Noise / timing | Raw winner errors | No guard, error only | No guard, predictive | Guard, error only | Guard, predictive | Final proposal errors |
|---|---:|---:|---:|---:|---:|---:|
| 5153008 midpoint | 20 | −0.316 | +0.439 | −2.587 | −0.218 | 0 |
| 5153008 previous | 20 | −1.058 | −0.108 | −3.033 | −0.508 | 0 |
| 5156006 midpoint | 11 | +14.998 | +12.300 | +16.028 | +12.894 | 11 |
| 5156006 previous | 11 | +17.217 | +14.589 | +18.279 | +15.207 | 11 |
| 5163008 midpoint | 0 | +17.489 | +19.226 | +18.397 | +20.203 | 0 |
| 5163008 previous | 0 | +17.503 | +19.251 | +18.423 | +20.232 | 0 |

On 5163008 the correct winner beat raw rank five by 26.197 and 26.366 under guarded prediction. The earlier fixed-gain comparison had promoted that 12-error rival. On 5156006 every variant preferred an 11-error replacement of an exact block.

[Native confirmation](choose517.py) requires the same guarded predictive winner at both timings. Refit the native RAKE using that proposal's dibits, excluding the symbol being evaluated. Require positive normalized soft evidence against stock. Test a stricter arm that also requires this under stock training. These use the same received samples. Both protected 5156006 and the two historical regressions, where unconfirmed proposals would change 16 → 25 and 15 → 21 errors. Both retained stock on three exposed exact controls. On 5138004 timing votes split between 18 and 23 errors, retaining 26. On 5153008 block 7 stock-trained evidence was −0.012922 and proposal-trained evidence +0.009238. Only the latter confirmation alone allowed the 18-bit repair. It also accepted block 6 on both 5153008 and 5163008, block 7 on 5163008, 5153003 block 6, 5143002 block 8 and 5137003 block 8, each exact. This comparison is retrospective.

## Bounded disjoint checks

[First freeze 105ade8](trial517.py) compares stock, guarded agreement, proposal confirmation as primary, and double confirmation. All edits are offline byte substitutions at explicit stock EOM 360, on nonweak interior blocks 1–8 with a first/refined split and a zero-delay list. Stock words must re-encode and match the delivered bytes. Keep missing and other endpoints. Reject any exact loss, newly wrong delivery, deterioration in an edited block or null acceptance. Require a disjoint exact gain. Select two nearest of 160 independent magnitude profiles per group as in [the earlier test](train516-results.md). Each triple is payload / fade / noise. Pair each disjoint signal with a filtered noise-only control on payload stream 1.

- Around 5151006 block 6 at −1 dB use 5172028 / 5171124 / 5173001 and 5172035 / 5171081 / 5173002.
- Around 5151157 blocks 6–7 at +2 dB use 5172103 / 5171285 / 5173003 and 5172141 / 5171190 / 5173004.
- Around 5135113 block 8 at +2 dB use 5172412 / 5171339 / 5173005 and 5172421 / 5171412 / 5173006.

Stock exact / wrong / missing was **4 / 1 / 1**. All three alternatives scored **5 / 0 / 1**. Five blocks reached scoring. Only 5173004 block 7 changed. Its first and refined decisions disagreed by 23 bits. The 21 stock errors were removed, leaving the whole payload exact. Both native margins were positive (+0.061946 and +0.225571). The guarded margins over the raw runner-up were 38.431 and 36.080. A post-selection audit also recovered the same word with full data and both unguarded variants. Zero losses, new wrongs, worsened blocks or null deliveries. One discordant pair has a two-sided exact sign p of 1. No demonstrated incremental gain from guarding.

Three conditional draws retained earlier payloads, fades and SNRs. Noise 5173007 on 5152182 / 5151006 at −1 dB was missing. Noise 5173008 on 5152585 / 5151157 at +3 dB was exact. Noise 5173009 on 5136108 / 5135113 at +3 dB was missing. Zero edits. Exclude these from disjoint totals.

[Second freeze b19e05f](replicate517.py) matched four of 160 separate profiles to 5171190 over blocks 6–7. At +1 dB use 5175071 / 5174074 / 5176001 and 5175141 / 5174127 / 5176003. At +2 dB use 5175112 / 5174145 / 5176002 and 5175201 / 5174094 / 5176004. Every arm delivered three exact and one missing. No wrong deliveries, edits or null acceptances. All three exposed blocks chose stock in both full and guarded scoring. This check did not replicate the gain and offered no incorrect stock delivery to repair.

Stock CPU was 12.472 s over the first 15 inputs and 7.062 s over the next eight. Additional list captures cost 7.031 and 4.634 s. First selector thread CPU was 3.531 s. On three follow-up blocks the separately timed full and guarded selectors took 1.620 and 1.819 s total, full first. These are single ordered diagnostic timings, with native correlation capture and builds excluded. Child RSS reflected parent allocations. No stand-alone peak memory or deployment cost estimate.

## Why the original repair needs caution

[Move the group boundaries](phase517.py) by zero through three intervals, retaining partial outer groups and scoring every observation once without wrapping. At midpoint on 5153008 block 7 the four gaps were −0.2183, +3.5456, +2.0502 and +2.1150. At the other timing they were −0.5077, +3.1320, +1.6629 and +1.5361. All three shifts and their four-origin average picked the harmful 20-error word. Its native proposal margin is positive. In contrast, 5163008 and 5173004 kept the exact word under every shift. All shifts on 5156006 retained the wrong challenger that native confirmation rejects.

At midpoint on 5153008 the original guard changed the gap by −0.658. Sequentially replacing training scale, estimated gain and predictive covariance contributed −0.039, −0.918 and +0.300. The first four evaluation intervals contributed −1.841, partly canceled by the next two groups. This allocation depends on intervention order.

[First-group diagnostic](edge517.py) holds the unguarded scale fixed and compares the same raw leaders. Use the simulator's clean observation only for attribution. On 5153008 the first-group midpoint gap was −3.051 with noisy training. Replacing only training interval 4 by its clean samples gave −4.998, close to −4.889 from removing it. On 5156006 the corresponding gaps were +10.134, +10.109 and +10.045. Replacing the four evaluation intervals alone with clean data gave −9.022 on 5156006. This distinguishes training sensitivity on one draw from strong evaluation noise on the other. It does not establish a general causal model. Scoring one interval at a time avoided the grouping choice but favored the 20-error edit at both timings with or without guards. Proposal confirmation accepted it. Reject.

[Previous-block anchor](anchor517.py) adds intervals 35–38 of block 6 at a common inferred origin, leaving interval 39 as a guard. Project the same three gain modes backward. Even after the previous block's 11 errors were repaired, all four origins at both timings favored the 20-error word on 5153008. Reject. [Fixed causal whitening](white517.py) reuses the earlier 12-lag fit from eight independent synthetic nulls, applied to observations and all design columns. RMS autocorrelation magnitude over lags 1–12 on the four observed noise components decreased from 0.214–0.219 to 0.160–0.163. On 5153008 the original midpoint gap became +0.272 and previous timing −0.195. This split forfeited the repair. Averaging still favored the harmful edit. Lower residual correlation alone proved insufficient.

## Reproduction and next action

Start with [the 516 setup](train516-results.md) at 8d0d2d580ddc7179f7072c333b9faebc34a1fbf3 and scripts through 9f7f236051084f69cce42d84af102c0ce2df5267. Linux x86_64, GCC 14.2.0 C++17 -O2, Python 3.12.16, NumPy 2.3.5. WID 0 SHORT with 360 payload bits, three preamble frames, 9600 Hz, −75 Hz, −20 ppm, single Gaussian fading path with 0.5 Hz two-sigma Doppler and eighth-order 300–2700 Hz edges. SNR referenced to 3000 Hz before filtering. Synthetic only. The passband templates assume the simulation's front end. Keep private captures outside Git. Use private scratch with the test directory on PYTHONPATH and all earlier caches. Skip trial517 and replicate517 if their capture directories already exist.

```sh
set -e
export OPENBLAS_NUM_THREADS=1
for name in predict517 choose517 trial517 replicate517 phase517 edge517 anchor517 white517
do
    python3 "$PYTHONPATH/$name.py"
done
python3 -c 'from predict517 import audit; audit((5172141,5171190,5173004,2,6,7),7)'
```

**Next experiment.** Does fractional interpolation at each lock explain the residual correlation left by the transferred whitening filter? Start with 5153008 and 5156006 block 7. Generate independent unit-noise inputs only, pass them through the existing simulated filters and sample at the captured absolute times and carrier estimates in native516/private. Compare equal-size training sets at the original and target locks with disjoint held-out noise. Check covariance prediction and whitened lag RMS before using a filter for ranking. Keep the original top 16, both timing predictions and all four fold origins. Separate effects of the gain fit and evaluation weighting. Check 5163008 and 5173004 as positive controls, both historical regressions and the exposed exact controls. Reject block deterioration, exact loss, newly wrong delivery or null acceptance. Freeze survivors before disjoint validation. Keep large panels on Sindri.

[PR #37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37) merged at 54bc5aa50022c6ae585dfbeae5081875f9fc6aae. On December 23 the latest [controller record](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-7948546509) still identified ARM64 1797937986617265973-6dc3cc6b7c90 and x86_64 1797937986260701209-0c1c1c0382b5. The earlier [#34 report](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34#issuecomment-7946673599) covers the separate replay. Private endpoint exports remain unavailable. Prioritize [pool_gate.py](pool_gate.py) on verified exports under the [frozen design](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md). Verify 709 tasks per target and 144 bridge pairs before interpreting 20,720 fresh weak dual pairs, gains, losses, new wrongs, noise controls, CPU, elapsed time and memory. Exclude smoke, bridge and x86 pilot from primary inference.
