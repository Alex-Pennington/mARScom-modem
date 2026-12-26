# 578 — rotating-frame uncertainty around the nearest mean rejected

**Decision, December 26, 2026:** Reject this covariance replacement.
No native WID 0 candidate or target word scored; no receiver, factor-two
or integrity protection change. After 566–576 failures, advance to a
separately validated observable timing/path geometry, not additional
surrogate covariance tuning.

## Frozen diagnostic

Use the 566 exact real FIR/guarded Walsh surrogate and ten new disjoint
sequence seeds (5780001/2, 5780101/2, 5780201/2, 5780301/2, 5780401/2).
Same known waveform, actual GLS fit covariance, 40 earlier anchors,
held horizons 1/2/4, eight common directional projections at each horizon.
The generator alone sees gains; held geometry is known by design.
This is not a native WID 0 model, decoded-bit test or independent
transmitter comparison.

Keep nearest GLS mean fixed in both arms. Baseline is 566 scalar
one-step diffusion, scaled by horizon. Candidate estimates per-path
radial and tangent chord second moments in the anchor-local complex
frame for each horizon. The phase displacement is represented by its
complex chord, not an unwrapped slope or deterministic phase offset.
Use exactly the 566 nonoverlapping, earlier-only calibration groups
(13/9/6); subtract the known coefficient fit covariance from each
uncentered innovation moment. Accept the orientation of an earlier
estimated anchor only if its squared norm is >=9 times the trace of
its 2x2 fit covariance. Require >=4 such groups and a similarly
supported current anchor, otherwise use the baseline isotropic path
variance. Count-shrink the two powers toward the h-scaled baseline
with two pseudo-observations, clip at zero, rotate back to the nearest
reference frame. Retain full GLS measurement covariance. The moment
debiasing is conditional on an estimated/noisy orientation, hence
approximate; the exact propagated fit covariance is not a claim of
exact orientation uncertainty. Unit checks cover rotation equivariance,
PSD, null fallback and weak-anchor abstention.

Same residuals and same RMS by construction (checked exactly).
Frozen strict sequence mean z² in [.5,2] and no worse Gaussian NLL
than baseline, numerical comparison 1e-12; unchanged RMS/directional
residuals satisfy the original nondegradation condition. Extra
descriptive tail check: count of marginal z²>3.84146 and maximum z²
must not increase on any sequence. Each sequence's 24 directions
are correlated; exceedance counts are not independent inference.

| Metric (10 paired sequences) | Nearest scalar | Local radial/tangent |
|---|---:|---:|
| Strict per-sequence pass | 9 | 4 |
| Strict plus tail nonregression | 9 | 3 |
| NLL gains / losses / ties vs baseline | — | 2 / 6 / 2 |
| Increased absolute directional residual | 0 | 0 |
| Marginal threshold exceedances (240 correlated) | 13 | 18 |
| Worst fast control z² (5780201) | 1.698 | 2.232 |
| Same control NLL change | — | +0.24712 |
| Same control tail exceedances | 3/24 | 7/24 |

Both null sequences abstain exactly; secondary-path orientation is
enabled on both nominal weak sequences under the *measured* SNR rule.
No stronger claim about physical weak-path identification follows.
A slow baseline just below the z² floor becomes .502 but worsens
NLL +.03783. Six NLL regressions, including slow and fast controls,
and increased tail exceedances are incompatible with the frozen
gate. The weak sequence with better NLL fails the stricter tail
screen. Do not choose a successful arm per held result.

## Reproduction, scope and next test

From the public research branch, Linux x86_64, Python 3.12.16,
NumPy 2.3.5, SciPy 1.17.0, single-thread BLAS:

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python -B tests/wid0_integrity/calibration578.py

Requires [calibration566.py](calibration566.py); deterministic public
generator, ten aggregate JSON lines plus CPU, no archive or credentials.
~0.43 process seconds, not native receiver cost. No full frozen native
regression, interoperability, ARM64/streaming or pool validation. No
breakthrough issue.

Next WID 0: stop extrapolation/covariance retuning on 566–578 surrogate
and preserve nearest plus factor two. The 552 fixed-lock affine and 554
operator attribution are not tests of prospective geometry transfer.
Verify a fresh public known-prefix geometry generator against the actual
native clock/resampler, real mixer, audio filter and receive sampling
operator. Estimation only from earlier known/independently agreed symbols,
disjoint guarded held segment with fixed offset and path controls
(including single, close-echo, weak/null, varying fractional timing).
Compare fixed nominal versus causal observed geometry under the same
matched real-noise/fit covariance and strict directional/RMS/NLL controls;
do not test disputed rivals until prospective calibration passes.
If geometry is nonidentifiable or native operator cannot be reproduced,
record the actual blocker and advance the next P0 backlog mechanism.
