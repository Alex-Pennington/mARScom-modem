# WID 0 SHORT · delay, preamble consistency and gain estimation

**December 25, 2026.** Keep factor 2 and every delivery guard. Changing the scoring delay alone cannot resolve either acquisition stop. Both stressed bursts still end with a correct prefix and no EOM. No additional delivery or measured throughput gain. This retrospective diagnostic reuses two synthetic payload/fade pairs at two noise settings each. There are no independent efficacy trials here.

## Coverage versus ranking

[Delay comparison](delay545.py) holds the acquisition grid and preceding agreed word fixed within each clip. Estimate the residual frequency once at the all-preamble fractional delay, then form a union of native and translated proposals over the four training folds and full fit, including integer and fractional spacings. Include the stock passes as rivals only. The reference word appears in both proposal families at every delay. It ranks first before deletions in all three models at all 16 clip-delay combinations.

The scores below are the smallest rival loss minus reference loss per thousand units of whitened received energy. Positive favors truth. The minimum ranges over all delays, rivals and common, candidate-specific and averaged linear path gains. Drop removes at most one test interval from the score. Refit also removes that interval and its guard from the training data for every remaining prediction.

| Noise seed | Payload/fade and block | Previous Hz | Delays in 9,600 Hz samples | Words | Nominal | Drop | Refit |
|---|---|---:|---|---:|---:|---:|---:|
| 5441002 | 5420505 B1, stress | +2.250 | 17.75, 18, 18.25, 18.75, 19 | 926 | 5.35410 | 1.09355 | 1.47294 |
| 5441001 | 5420505 B1, nominal | −0.250 | 18.5, 18.75, 19 | 473 | 18.21040 | 12.73273 | 11.86550 |
| 5441006 | 5420502 B5, stress | −1.125 | −19, −18.75, −18.5, −18 | 880 | 1.51504 | −3.09719 | −4.43227 |
| 5441005 | 5420502 B5, nominal | −0.750 | −20, −19.5, −19.25, −19 | 514 | 14.67972 | 9.97574 | 10.22832 |

## Why 5441006 reverses

At each spacing the worst linear refit uses common gains and omits zero-based Walsh interval 10. The same native-only rival differs in 22 information bits and 15 coded positions including 10. [Direct least squares](rival545.py) reproduces the four margins of −2.00472, −2.85401, −3.58169 and −4.43227. No contender supported by both proposal families beats truth in this particular refit. Retain all rivals.

The [synthetic replay](rival545.py) verifies the captured audio digest, clean reference reconstruction and injected noise. Conditional on the true fade, TX scaling and noise variance before receive filtering, the two clean signals are separated by 6.14070 in units of twice the noise standard deviation. The observed log likelihood favors truth by 49.66065 nats. This comparison requires simulator knowledge.

At −18.75 samples that pair starts at +4.05709. Dropping the test contribution of +3.03685 leaves +1.02024. Removing the interval from training takes the margin to −1.85090. Clipping the additional 26 samples per side takes it to −2.85401. Most of the training effect falls outside the two adjacent test intervals.

[Clean and noisy substitutions](contamination545.py) keep the noisy lock fixed. Under the full guard the clean/clean margin is +28.98457, noisy training alone +22.34171, noisy test alone +14.22519 and both noisy −2.85401. Thus the joint perturbation is necessary for this reversal at these coordinates. On nominal 5441005 the same injected rival gives +54.65838 with both noisy. It was absent from the nominal list.

## Why 5441002 stops

[Quarter one](preamble545.py) loses 0.59159 per thousand of preamble energy. Starting at the best single-path model, switching from 300–2700 to 450–2550 Hz contributes −0.90274, adopting the dual timing −0.07657 and adding the echo +0.38772. This decomposition depends on order. The echo terms across the three repetitions are +0.42575, +6.05277 and −6.09080. At the full-data spacing of 18.25 the quarter would gain 1.5288, but using that spacing to rescue the held-out fold would reuse its samples.

[Independent fold fits](clock545.py) cross shared versus per-frame timing with zero versus profiled residual carrier, keeping the receive pulse fixed. Both single and dual models select their own training-only carrier from −3 to +3 Hz in 0.125 Hz steps. Each fold excludes a quarter plus a 32-sample guard on each available side. Conditional on the stored lock, carrier profiling raises the first-quarter advantage to +6.24552, shared timing alone to +1.60305 and both to +4.09385. None makes all integer delay estimates agree on either stress stop. The nominal controls remain stock deliveries. No change to preamble admission.

## Falsification of alternatives

[Gain order](order545.py) on the fixed 5441006 rivalry gives 0, 14 and 66 negative refits for constant, linear and quadratic gains across four spacings, three predictors and 40 omissions. These 480 correlated checks per order are diagnostics. All three orders retain positive margins against this rival on 5441005.

[Constant gains](constant545.py) then survive the full 880-word union on 5441006. The worst drop and refit margins are +3.42059 and +4.18178. On 5441002 the reference instead ranks 2–6 in every model and spacing, with minimum nominal margin −3.85805. Stop on that failure. [Previous-word prediction](prior545.py) and the target common Walsh component both prefer linear gains on all four clips and all spacings, even after any single score deletion. Neither distinguishes which clip needs constant gains. Reject the switch and both selectors.

## Recovery overrides on complete messages

[Native cross-check](overrides545.py) uses the six archived refined-to-final changes from influence544. At each of the three fixed timing hypotheses, the original in-sample fit favors the recovery on all six, including both harmful deliveries. On 5411503 B5 both words select the same early timing. Forcing the center or late timing increases the wrong word's lead from 0.43233 to 2.10540 or 2.07401. Timing selection alone cannot explain the failure.

Split each block into 13 consecutive pairs of 96-sample segments. Fit per-word gains on the guarded interior of the even segment and evaluate the odd segment, then reverse. Select one timing per word from training only. Positive denotes lower normalized prediction loss for the recovered word, scaled by 1,000. The candidates already saw the waveform. Only the gain and timing fits have held-out samples.

| Seed and block | Bit errors before → after | Trained even | Trained odd | EOM |
|---|---:|---:|---:|---|
| 4806902 B2 | 17 → 0 | +27.17 | −0.65 | yes |
| 5350501 B4 | 17 → 27 | −33.47 | −66.86 | yes |
| 5410501 B4 | 18 → 5 | −21.28 | −38.73 | yes |
| 5411503 B5 | 0 → 16 | −42.49 | −76.95 | yes |
| 5420505 B1 | 26 → 21 | −22.72 | −61.84 | yes |
| 5370503 B3 | 14 → 18 | −6.69 | −36.11 | no |

Both harmful deliveries get a negative sign in both directions, as do both helpful partial corrections. The exact repair splits. Reject this as an override veto. The incomplete prefix stays separate. These are local archived cases, including the local 4806902 reconstruction. No private Sindri task was replayed.

## Reproduction and handoff

Start from [0063a516](https://github.com/Alex-Pennington/mARScom-modem/commit/0063a5167260fac6ead525b046deb6f90f071730) with the [544 prerequisites](covariance544-results.md) and diagnostics through [1ae91908](https://github.com/Alex-Pennington/mARScom-modem/commit/1ae919088a7213b23d8da1347d9c29aedb9d807d). Use the private acquisition544 grids and original archive for influence544, plus the existing noise537, channel542 and delivered538 probes. Use the absolute tests/wid0_integrity directory on PYTHONPATH from private scratch. Intel Xeon Platinum 8573C x86_64, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and GCC 14.2.0 with C++17, -O2, -static, -pthread, -ffp-contract=off and factor 2. No raw data in Git.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
for step in delay rival preamble clock contamination order constant prior overrides
do
    python -m "${step}545"
done
```

The nine script files give SHA-256 `41c523df6c9e783cc7052585da6e59be4ff8424844c4ae427664f85e3f1d50d1` via `LC_ALL=C bash -c 'sha256sum *545.py | sha256sum'` in the test source directory. No candidate cleared the guards, so no new independent message panel, null panel or pool request. No production latency or generalization claim.

The [controller report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) and [published cells](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) still lack accessible private task exports. The sums of the published primary cells remain 108 gains and one exact-to-wrong loss among 20,720 pairs. The controller reports 59 of 144 shared discrepancies. L fails. Verify the two private exports with pool_gate before independent interpretation.

Next separate gain-transfer error from word-dependent training on the five complete override comparisons. Hold timing at center and compare training on the common Walsh component, each word separately and an identical fit on matching coded intervals only. Exclude mismatched waveform support and both guards from the shared fits. Report training rank and abstain on insufficient support. Score only differing intervals on the opposite parity, then repeat at early and late timing. Require both signs correct on every complete comparison before considering a new rule. Keep the incomplete prefix separate and all admission and EOM protections intact.
