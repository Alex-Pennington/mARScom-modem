# 602 — decision-marginalized timing fails calibration; two fresh complete wrong EOMs

**Decision (2026-12-26): reject decision-marginalized timing innovation; elevate a new independently seeded synthetic wrong-EOM mechanism observation.** On two opposite ramp twins of a single new weak-channel seed, existing final recovery overwrites an exactly refined target word with 19 and 22 wrong payload bits respectively, yet subsequently detects the correct-length EOM. No receiver threshold, integrity gate, timing loop or decision changed. These are deliberate physical waveform perturbations, not new candidate-induced regressions, field-rate estimates, or an acceptance result.

## Frozen diagnostic

Use the [599](timing599-results.md) trace and generator on four disjoint seeds 6020101/0103 at raw −6 dB, 6020102/0104 at −12 dB. Same 240-bit payload, noise draw and weak two-path waveform (0.55 echo at +10 samples) per seed. Apply ±3.6 samples (0.9 chips) envelope delay via one-symbol step or 24-symbol raised-cosine ramp starting two symbols into word 1, with carrier-delay rotation compensated; phase-only arm applies matched rotation without displacement, null uses same noise alone. The native loop is not altered. All four hypotheses' PRE-frequency left/center/right amplitudes squared and summed, then use the native bounded parabolic estimator on those powers. Compare native mixed-frequency vertex, same-pre selected, same-pre TX-known (offline oracle diagnostic only) and same-pre marginalized. Convert local vertex to absolute timing offset tau+x*dl in 9600-Hz samples, subtract same-seed same-symbol baseline estimate, compare with known imposed envelope displacement. Primary settled window symbols 28–39 (exact ±3.6 samples); ramp window 4–25 uses midpoint approximation to time-varying delay. Early symbols 0–1 test equal observable state before disturbance. Predeclared requirement: lower mean absolute timing error for each seed, aggregate sign agreement not lower, phase-only error not higher per seed. No truth fed into RX.

## Trace and eligibility

32/32 trace-on/off exactly identical decoder outputs; 28 signal target words observed; 24/24 perturbed pairs identical prior state/outcome and different target input fingerprints. No null EOM/payload (all four nulls report acquisition indication; no complete target trace). Four base exact. Early pre-disturbance paired difference zero for every estimate.

| Arm | Exact / total | Complete wrong EOM | No EOM | Paired exact losses |
|---|---:|---:|---:|---:|
| Base | 4/4 | 0 | 0 | — |
| Step ± | 4/8 | 0 | 4 | 4 |
| Ramp ± | 5/8 | 2 | 1 | 3 |
| Phase ± | 8/8 | 0 | 0 | 0 |
| Noise only | 0/4 | 0 | 4 | n/a |

All four −12 dB step arms lose EOM; −6 dB 6020101 drift+ also loses EOM despite first three decoded words exact. The two **opposite weak ramps 6020104** each preserve correct EOM and length 240 but corrupt the target word: first-pass → pre-recovery refined → final errors 23→0→19 and 20→0→22; neighboring first and third words exact in all three stages. Different physical arms of one seed, not two independent cases. Both previously exact under the matched unperturbed baseline. This provides a fresh controlled falsifiable wrong-EOM case for W0 I02: the final recovery stage damages a correctly refined word. The trace labels alone establish the stage, not which recovery candidate metric caused it. A second trace should isolate the actual eligibility, candidate provenance, selected metric and native ties; preserve the original guards and never use the known truth to rank candidates.

## Timing measurement

| Primary plateau timing, 16 arms × 12 symbols | Native | Same-pre selected | Same-pre known | Marginal |
|---|---:|---:|---:|---:|
| Absolute error, samples (lower better) | 3.0572 | 3.0670 | 3.0292 | 3.0614 |
| Sign correct /192 | 125 | 123 | 124 | 121 |
| Nonconcave /192 | 47 | 47 | 121 | 133 |
| Step error (8 arms) | 3.8389 | 3.8606 | 3.8649 | 3.8443 |
| Ramp error (8 arms) | 2.2756 | 2.2734 | 2.1935 | 2.2786 |
| Phase-only absolute false displacement, samples (8 arms) | .6183 | .6200 | .5950 | .5004 |

Per seed (native→marginal, samples, signs out of 48 timing observations, phase-only samples):

| Seed | Timing error | Sign | False phase displacement |
|---|---:|---:|---:|
| 6020101 | 2.7042→2.7599 | 33→32 | .3617→.3579 |
| 6020102 | 3.3487→3.4049 | 29→28 | .9622→.6914 |
| 6020103 | 3.0856→3.0355 | 26→26 | .4282→.4254 |
| 6020104 | 3.0905→3.0454 | 37→35 | .7209→.5271 |

Ramp-window timing MAE 2.4467→2.4815, sign 236/352→231/352, nonconcave 68→201; phase-only error .6722→.6188. The measured small phase benefit does not validate timing. Both true and selected hypotheses, and marginalized energy, have poor absolute step localization with this native loop. The raw estimates include baseline offsets and ongoing loop perturbation; these are observed same-symbol differences, not independent estimates of absolute physical position. With only four seed clusters, no formal significance or transfer claim. Do not switch timing loop or activate a secondary path. Suspend curvature/energy selector; alternative channel history remains open.

## Reproduction

Linux x86_64, g++ 14.2.0 C++17 -O2 -ffp-contract=off, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. Freshly compiled from prepared [595–596](carry595-results.md) source and public [599](timing599.py) trace changes. From research branch root, use new output directory:
```sh
python tests/wid0_integrity/marginal602.py --root . --out /tmp/marginal602
```
Optionally use --probe with a separately built identical 599 binary; official reproduction builds the source. Aggregate rows in summary.jsonl include all frozen window metrics; no raw data, payloads, waveform, traces, caches or binary committed. No full clean-clone verification or pool acceptance; no breakthrough issue.
