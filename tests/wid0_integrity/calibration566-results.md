# 566–567 — guarded path/horizon calibration fixture (not native WID 0)

**Decision, 2026-12-26:** Reject full horizon-specific covariance, linear
two-history extrapolation, pooled two-path diffusion and count-shrunk
per-horizon path variance as replacements. These are small deterministic
synthetic *model* diagnostics, not native WID 0 or delivery evidence.
Maintain factor-two and all existing integrity protections.

## Evidence coverage and scope

563 used all five eligible distinct earlier-agreement prefixes remaining
at the calibrated 554/558 geometry. Metadata-only inventory excluding the
two 558 and five 563 sequences finds 46 other archived synthetic waveforms
in 15 setting combinations, all -3 dB; some have different signs, delays,
single/null path or filters. The original calibrated operator requires
matched +75 Hz, +20 ppm, equal nominal paths, 450–2550 Hz, negative lag
and a contiguous agreement prefix. There is no unused eligible matched
prefix or high-SNR geometry in that inventory; differing archive settings
are not assumed valid for that operator. No archive samples, IDs, disputed
target or decoder outputs used in this test. Do not rerun old panels.

Prepare a closely related but deliberately simplified public fixture:
five Walsh-chip sequences per subword segment, half-rate two samples/chip
and rolloff .35 RRC pulse family, two path columns with known 5/10/20-sample
delay, 192 held samples and 64-sample edge guards. A separate 21-tap
real-to-complex FIR plus explicitly injected 0.0005 diagonal noise yields
actual observation covariance R = M Mᵀ + load I (scaled by generator noise).
Each guarded noise input and waveform support is disjoint across segments;
no cross-segment FIR overlap. Verify covariance entries by direct products,
and each GLS coefficient covariance K R Kᵀ against inverse normal.
The time-varying synthetic gains are constant *within* each segment and
change across them; exact native matched-filter/clock/image operator,
within-segment evolution, native WID 0 coding, uncertain acquisition,
bit decisions and decoding remain untested. Known Walsh rows are
synthetic predecoded training/evaluation geometry, not true WID 0 payloads.
Generator gain truth does not enter the predictor; exact noise covariance
and path delay are supplied geometry, not estimates.

For each of ten independent deterministic sequence seeds, use 40 guarded
known training segments and held horizons 1, 2 and 4 from the last
training segment. Calibrate on nonoverlapping groups inside the prefix
strictly earlier than the final anchor (13/9/6 groups respectively).
Use four fixed Walsh-row changes (bit-like contrasts, not coded bits)
and four quadrature span directions per horizon, defined only by known
waveform geometry and nearest prediction. 24 correlated projections per
sequence, not 24 independent trials. Test two seeds each for easy/static
strong, slow asymmetric, fast, weak secondary and zero-signal null.
Prior fit noise propagated exactly; positive semidefinite process
covariance estimated by innovation second moment minus fit and target
noise, clip negative eigenvalues. No held residual or known gain truth
used to calibrate. Baseline is nearest GLS gain with h-scaled isotropic
one-step process covariance; a surrogate analogue, **not** the native
563 nearest predictor. Gate per sequence: RMS/absolute directional errors
not worse, mean z² 0.5–2, NLL not worse than baseline (1e-12 numerical
comparison). Report candidate versus same paired nearest baseline.

## 566: full covariance and causal slope

Two candidates:
- nearest mean, path-correlated full 4x4 process covariance estimated
  separately at each horizon;
- linear causal two-point extrapolation, process second moments estimated
  for the same extrapolation using earlier prefix groups only. Propagate
  exact previous and latest fit covariance with squared weights.

| Metric (10 paired sequences) | Nearest scalar | Full covariance | Slope with full covariance |
|---|---:|---:|---:|
| All diagnostic conditions pass | 8 | 4 | 0 |
| z² interval pass | 8 | 6 | 10 |
| RMS gains/losses/ties vs nearest | — | 0/0/10 | 2/8/0 |
| NLL gains/losses vs nearest | — | 5/5 | 2/8 |
| Increased absolute projection errors (of 240, correlated) | — | 0 | 148 |

Full covariance exact same mean, but worst weak-path control z² 3.048
versus 2.187 and NLL +0.31222. Both fast controls move z² below .5;
one slow control worsens NLL. The slope regression is substantial: worst
RMS +232.91% (weak path), worst NLL +0.93452 (slow); an improved z²
interval cannot rescue inaccurate means. Reject both. Calibration counts
13/9/6 are small relative to a full 4x4 covariance. This motivates a
lower-dimensional rather than post-hoc scalar adjustment.

## 567: new disjoint lower-dimensional test

New independent sequences, same five geometry strata and guard,
seeds 5670001/2, 5670101/2, 5670201/2, 5670301/2, 5670401/2,
none from 566. Same baseline and frozen gate. Nearest mean in *all*
arms (no extrapolation). Pool real and imaginary innovation powers
within each path, subtract actual coefficient estimation covariance,
pool per-step powers across all horizons before clipping; compare (1)
h times that pooled two-path diffusion and (2) horizon-specific powers
count-shrunk toward the pooled model using two pseudo-observations
(two path powers). Retain exact full GLS noise covariance even when
process covariance is diagonal. Fixed method, no 566 held results
enter estimation, no per-case post-hoc arm choice.

| Metric (10 paired sequences) | Nearest scalar | Pooled paths | Shrunk paths |
|---|---:|---:|---:|
| All conditions pass | 10 | 8 | 8 |
| z² interval pass | 10 | 10 | 10 |
| RMS/directional regressions | — | 0 | 0 |
| NLL gains/losses vs nearest | — | 8/2 | 8/2 |

Both candidates worsen the same fast control (NLL +0.02182 / +0.03293)
and slightly worsen a null control. Both improve the same slow and weak
cases, but per-sequence strict acceptance fails. Do not pool candidates
or claim a robust gain from 8/10 NLL wins. The 566 and 567 baseline counts
are on different seeds, not a cross-panel improvement. No candidate is
accepted, no EOM rivals scored.

## Reproduce and next hypothesis

Public standalone [calibration566.py](calibration566.py) and
[calibration567.py](calibration567.py), Linux x86_64, Python 3.12.16,
NumPy 2.3.5, SciPy 1.17.0:

    cd tests/wid0_integrity
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B calibration566.py
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B calibration567.py

A complete run generates 10 synthetic sequences + aggregate CPU per script
with no archives, credentials or raw export. CPU ~0.47 and ~0.43 s
respectively, not receiver cost. No delivery or interoperability tests
are implied. No public breakthrough, no change to receiver defaults.

Next WID 0 alternative: the surrogate covariance-only improvements fail
the per-control gate. Separate predictable deterministic per-path phase
trend from random innovations using training-only phase increments
weighted by GLS uncertainty, abstain on weak/null geometry and freeze a
causal complex rotation forecast (not a linear Cartesian extrapolation)
with phase uncertainty propagated. Falsify on new disjoint easy, fast,
weak and null controls with identical RMS/NLL/directional gates. If this
passes, adapt/verify native forward/noise operators on separately pinned
new native geometry with actual earlier agreement and compare the native
nearest baseline before scoring disputed EOM words. Do not tune to
566/567 sequences or revisit 558/559/563 rejected models. Archive
coverage gaps and private #39 export remain separate. Return to P0
Appendix C time-varying raw pilot/data transfer after this bounded turn.
