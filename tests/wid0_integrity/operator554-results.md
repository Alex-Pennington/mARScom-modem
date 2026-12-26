# Native operator 554: waveform attribution and guarded covariance rejection

December 26, 2026. Baseline: timing552 and synthetic operator553, source at
9eaecb147b1d8d70fa39776322af5e86abe7e351. **Preliminary diagnostic, not a
validated delivery improvement. Retain all factor-2 guards; no production change.**

## Fixed diagnostic

Reuse the frozen 5471002 fixture (5350501 B4, early lock, odd training, zero-based
rival 280 of 689, seven bits different, nested omission 10). Compare intact
(40) and the existing twelve-bit rival with omissions 12 and 17. The synthetic
channel has two equal-power paths at 1 ms separation, +20 ppm, +75 Hz,
450–2550 Hz audio filtering and -3 dB nominal SNR with +2 dB extra noise.
The waveform, lock and candidate list are unchanged. Exact simulation geometry
and known fade draw are **diagnostic inputs only**, not a practical estimator.
No new message panel, transmitter, payload, receiver, or production-default edit.

Reconstruct the native clock (32 taps, 1024 phases), transmitter pulse and real
carrier, zero-padded analytic transform, delayed paths with gain basis *before*
the filter, real RF audio filter, mixer, matched filter, linear fractional
receiver sampling (0.26385948 samples) and phase correction after interpolation.
Use a widely-linear real representation A+B and i(A-B) sharing a single complex
gain per basis term (40 real columns, equivalent to 20 complex coefficients).
The image does not have an independent free gain. The native synthetic fading
draw verifies the difference of exactly replayed clean counterfactuals, matching
the archived draw order explicitly. After fitting one common transmitter scale,
relative L2 differences at the raw input and recovered grid are <2e-8 for both
rivals. This is an exact-geometry check, not evidence of successful acquisition.

## Clean waveform representation

The pair and delta columns are **squared whitened residual energies**, not
BER, relative L2 error, or percentages of deliveries. All use the frozen
552 weight and a shared fit to both clean alternatives. Positive margin favors
the correct alternative at the already resolved lock.

| Seven-bit rival, omission 10 | Pair error | Delta error | Margin |
|---|---:|---:|---:|
| 552 exact geometry projection | .317622 | .070969 | +.594606 |
| Known clock, cubic RX, post-filter basis | .311707 | .069572 | +.583095 |
| Known clock, linear RX, post-filter basis | .204951 | .043140 | +.823800 |
| Known clock, linear RX, pre-filter basis | .203264 | .042682 | +.820321 |
| Pre-filter + physical conjugate image | .002953 | .000488 | +.790352 |
| Exact clean waveforms (oracle) | 0 | 0 | +.727702 |

With both fractional sampling and real image modeled, pair error falls 99.07%
and delta error 99.31% relative to 552. This does not establish a payload
gain. At the twelve-bit omission 12, the new errors are .00300649/.00021288
and margin -.00068427 (exact -.0197226); omission 17 gives
.00304250/.00025291 and +4.237733 (exact +4.229421). With no clock correction
and the fixed origin (not reoptimized), the seven-bit pair error is 18.5836.
The real image matters more here than in static calibration 553.

## Actual noisy training and score

Hold prior observable agreement, target, and nested training masks fixed.
Refit candidate-specific gains from the prior observed word and target's
allowed training with the physical basis and existing blend .5. Recompute
the matching predictive covariance. The general real-coordinate solver
reproduces the old complex solver under its original model. A fresh synthetic
white-noise stream 5541001 checks the fractional real-noise covariance against
a direct impulse Gram to 1e-12 and actual samples to 4.34e-13. Normalize by
mean complex noise energy; add .0005 load per real component. Refit prior
scale 1.051916 (old 1.027222; circular-noise model 1.028032).

| Rival, omission | Old | New frozen weight | Matched circular | Actual real noise (score only) | Full matched real |
|---|---:|---:|---:|---:|---:|
| 7, 10 | -2.183104 | +.563632 | -.726631 | -1.129162 | -1.037363 |
| 7, intact | +3.233990 | +5.566819 | +4.088848 | +3.752468 | +3.744559 |
| 12, 12 | +1.318448 | +1.147340 | +.030709 | -.394629 | -.359775 |
| 12, 17 | +6.561101 | +5.983249 | +4.662898 | +4.279758 | +4.267770 |

The apparent rescue under the old covariance is not stable. Full-real
seven-bit normalized margin is -1.938440 with clean target training and
noisy score, +31.218633 with noisy target training and clean score, and
+29.928811 with both clean (earlier prior remains noisy). The analogous
twelve-bit values are +1.720578, +32.929263, +31.980297.

Hold the full-real predictor fixed and ablate only the covariance
components. Columns substitute the exact center and/or exact waveform
difference in the score; no refitting.

| Rival omission, weight | Predicted | Exact center | Exact delta | Both exact |
|---|---:|---:|---:|---:|
| 7/10 physical noise only | +8.742051 | +7.257440 | -1.444895 | +2.007641 |
| 7/10 propagated training | +6.376717 | +6.154044 | -1.588739 | +1.794016 |
| 7/10 prior gain term | -.963965 | +.562980 | -2.641899 | -.632197 |
| 7/10 full | -1.037363 | +.479953 | -2.668147 | -.690204 |
| 12/12 physical noise only | +6.923173 | +5.990533 | -2.911824 | -1.279711 |
| 12/12 propagated training | +4.947387 | +4.911523 | -2.969203 | -1.329596 |
| 12/12 prior gain term | -.271780 | +.972476 | -2.404697 | -1.148363 |
| 12/12 full | -.359775 | +.878921 | -2.406631 | -1.164516 |

Prior projected gain uncertainty changes the seven-bit decision even with
exact waveforms. Removing it is not justified: noise-only apparent success
on the twelve-bit control conflicts with the exact-waveform score.

## Noise-only exact-waveform reference

Use an exact-waveform contrast with loaded real covariance. Conditional
sign risk uses the actual unloaded physical noise variance (adjoint check).
Eight independent noise draws 5541101–5541108, applied to both A and B
counterfactuals and reused across omissions, give 0/8 sign errors each
direction for each of the four diagnostic contrasts.

| Rival, omission | Old exact margin | New exact margin | Mean/SD | Observed/SD | Conditional sign risk |
|---|---:|---:|---:|---:|---:|
| 7, 10 | +.727702 | +4.223741 | 3.38170 | +.11405 | .0360% |
| 7, intact | +5.393163 | +14.703104 | 3.62874 | +.36995 | .0142% |
| 12, 12 | -.019723 | -2.692298 | 2.85195 | -.08641 | .2173% |
| 12, 17 | +4.229421 | +9.534837 | 3.07105 | +.28406 | .1067% |

The retrospectively selected observed twelve-bit score is wrong even with
exact waveforms. These probabilities condition on known clean alternatives
and this specific lock, fade and held-out mask. They are not estimated
message error rates, prospective p-values, or universal lower bounds.
The fresh draws do not vary the geometry, candidate list or fade.

## Reproduction and decision

Code: operator554.py, transfer554.py, realnoise554.py, oracle554.py,
weight554.py, in this directory. The code depends on existing research
harness modules (especially tangent552 and channel542) and their
digest-verified archived **synthetic** fixtures. Run in the same private
replay workspace as timing552, with the pinned modem source/native helper
and `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python <script>.py`.
Python compile and all five runs passed. A public clone alone does not
contain the original fixture exports; raw evidence is deliberately not
published. This is not a new breakthrough submission. The five scripts'
sorted sha256sum listing digest is
4723103b00b72557561723a36ba2c6d13807e64785531bfc2913f67897054a70.
Local Linux x86 process CPU seconds, approximate per contrast: projection
3–6, transfer 14–15, real-noise retraining 21–26, oracle 3–4, ablation
25–26. Not representative of native receiver cost. No new null run;
the existing 5472003 abstention is not revalidated here.

**Next:** calibrate prior predictive uncertainty without the target:
fit two older observably agreed words and forecast the next agreed word,
compare one-word and multiword normalized directional residuals before
returning to B4 (5350501); use the analogous held-out earlier word on
5411503 B5. Check gain-kernel approximation over the expanded time interval
before choosing basis length; freeze it before the target. Keep oracle
geometry diagnostic, retain the prior term unless held-out evidence
supports change, and preserve the seven- and twelve-bit omissions, intact,
5481005/6/7, 5472003 null and factor-2 guards. Do not expand a panel or
tune to the known wrong outcome. Native geometry estimation remains
unresolved. No new pool submission or production change.
