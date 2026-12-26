# 558–559 — earlier-word predictive calibration, not admission

**Decision (2026-12-26): reject the two-history-word predictor as a replacement
for the previous-word predictor, and reject the tested older-word compatibility
screen. Keep all existing integrity protections and the factor-two ambiguity
rule. No disputed EOM word or rival was scored; no delivery-gate change.**

## Question and frozen diagnostic

The real-noise/image matched-operator controls in
[554](operator554-results.md) leave an unresolved transfer problem: a wider
history fit can reduce nominal uncertainty while changing the expected
waveform. Does adding an older agreed word improve the prediction of a
separate, earlier agreed word? Do not use the disputed B4/B5 payloads for the
answer.

Use archived synthetic seeds 5350501 (B1/B2 -> B3) and 5411503
(B2/B3 -> B4), zero-based block names. B4 in the second sequence is an earlier
agreement, not its disputed B5. All three native passes must agree on each
word. Agreement is conditional evidence, not independent ground truth.
Hold the recorded lock, geometry, physical simulator secondary path and exact
75-Hz carrier in the forward operator fixed; the earliest recovered carrier
defines a common coordinate only. The reference replay is used for archived
geometry/digest verification, not the clean waveform, noise realization,
payload truth, or disputed target in fitting. This is an oracle diagnostic,
not a deployable receiver.

Freeze Gaussian gain feature support on [-5.25, 1.25] relative words:
12 columns had maximum Gram error 1.18348e-4; 20 gave 2.12344e-10
(tolerance 1e-9). Extra columns to order 24 have design norm ratio at most
6.6716e-7. Guard 192 half-rate samples at both word ends, with the retained
observation separation checked against FIR support; 2,176 complex
observations per word. Both history arms use the closest training word's
quadratic estimate of noise scale and per-path prior power, identical
per-digit real covariance and 0.0005 diagonal load. Evaluate four fixed
bit-change directions (3,12,21,30) and four fixed 640-sample phase spans with
directions formed from history only and the observed agreement word. Use the
same directions in both arms. These eight correlated projections are not
eight independent trials.

For direction v, A the stacked-real test design, E=A^T v, H the penalized
training normal matrix and T_j each training map, c_j=T_j^T H^-1 E.
Propagate the full finite FIR covariance R, not a digit-independence
approximation: variance = scale*(v^T R_test v + sum c_j^T R_j c_j)
+ .5*power*||E-sum X_j^T c_j||^2. Test dense/sparse covariance agreement
to 1e-10. The point forecast does not use the held observation. Average
Gaussian negative log score omits the common constant. Frozen diagnostic
requires both sequences to have two-word RMS no worse than one,
mean standardized squared error in [0.5,2], and NLL no worse than one.

## 558 results

| Held earlier agreement | History | Projection RMS | Mean z² | Mean NLL |
|---|---|---:|---:|---:|
| 5350501 B3 | nearest | 2.862170 | .670917 | 1.575031 |
| 5350501 B3 | two | 2.694684 | .738557 | 1.555300 |
| 5411503 B4 | nearest | 2.582481 | .425270 | 1.446954 |
| 5411503 B4 | two | 3.807047 | 1.356595 | 1.856417 |

5350501 passes the diagnostic (-5.85% RMS), but all four bit-projection
absolute errors increase. 5411503 fails (+47.42% RMS and worse NLL).
All 16 paired two-word predicted SDs shrink even though transfer can
degrade. Prior residual accounts for roughly 29–75% of the variance.
Process CPU 9.34/8.50 s per sequence; not an operational receiver budget.
No confidence intervals from these two selected sequences. Neither narrowing
uncertainty nor approximately unit mean z² alone establishes calibration.

## 559 follow-up: history-only compatibility screen

Retrospective mechanism test after 558. Predict the recent history word
from the oldest only, with scale/power from oldest only, never read the 558
held observation into this fit or score. Compare with zero-mean prior on the
same eight directions. Frozen pass rule: mean z² [0.5,2], max |z| <=3,
and strictly lower mean NLL than zero prior. This is a separate observational
check, not fresh independent validation; it must distinguish the 558 pass
from the 558 failure before considering generalization.

| Sequence | Zero prior RMS / z² / NLL | Older-only RMS / z² / NLL | Max abs z | Compatible? |
|---|---|---|---:|---|
| 5350501 | 8.221004 / .694823 / 2.832529 | 2.268250 / .234814 / 1.509221 | .78423 | No |
| 5411503 | 11.110892 / 3.077820 / 3.530984 | 3.107519 / .638561 / 1.414018 | 1.47864 | Yes |

The proposed screen **inverts** the wanted decisions: rejects the
558-pass history and accepts the 558-fail history. Both forecasts improve
on a zero prior, so removing the calibration bound would accept both and
still not discriminate. Do not tune a threshold on these outcomes or
interpret the inverse as a validated detector. CPU 6.54/5.40 s per sequence.

## Reproduction and limitations

Source: [calibration558.py](calibration558.py),
[innovation559.py](innovation559.py). Executed on Linux x86_64,
GCC 14.2.0, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. From the existing
archived synthetic diagnostic workspace configured for 554 (same pinned
source dependencies kernel547, geometry546, operator554, realnoise554,
transfer554), in that directory:

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B calibration558.py
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B innovation559.py

Both completed; no private raw captures or per-case export are included.
This is not a fresh public-clone reproduction kit or an acceptance pass.
No breakthrough publication is warranted. No pool submission or repeated
large panel.

## Next falsifiable test

Retain this failure mechanism as open. Before any WID 0 disputed-target
reevaluation, select disjoint archived earlier agreement triples (excluding
both above sequences and the disputed words) with matched waveform geometry
and three-pass agreement; freeze a leave-one-word-out comparison of
nearest-history, two-history and a history-adaptive uncertainty candidate
using only prior agreed-word innovations. Estimate scale/power from the
training prefix alone. Compare held projection RMS/NLL, bit-direction
errors, calibration, and paired nondegradation in each held sequence,
including easy controls. Reject a candidate that shrinks variance without
improving prediction or worsens a held control; do not fit a scalar to these
two failures. If the disjoint archive or sufficient independent controls
are absent, record the dependency and advance another backlog item. No
rival scoring or admission until independent calibration and frozen
integrity gates pass. Next bounded work in the shared backlog: Appendix C
remaining first-burst wrongs, physical endpoint/fractional-sample and
secondary-path timing consistency, preserving all 49 probe-assisted
primary recovery identities and established protections.
