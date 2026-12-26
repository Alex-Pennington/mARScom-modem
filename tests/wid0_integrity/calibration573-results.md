# 573 and 576 — causal phase prediction and earlier-prefix transfer gate rejected

**Decision (December 26, 2026):** Reject both candidates. Phase rotation
can improve several model-matched surrogate forecasts, but fails strict
per-sequence no-regression calibration. Earlier-prefix transfer
validation does not reliably identify the held regression. This is
standalone guarded Walsh/FIR calibration, **not native WID 0**. No
disputed EOM target or rival scored; retain factor two and every
integrity protection. Endpoint independent evidence still unavailable;
not an alteration of the frozen endpoint study.

## 573 — causal path rotation

Ten newly disjoint sequences 5730001/2, 5730101/2, 5730201/2,
5730301/2, 5730401/2 (566 easy/slow/fast/weak/null generator and
exact shared real-input FIR noise covariance). Earlier 40 GLS fits,
future horizons 1/2/4, eight shared fixed directions each: correlated
24 projected errors per sequence, 240 overall, not bit decisions.
Phase fit from first 20 anchors in ten disjoint adjacent pairs; per
path SNR gate 9, minimum six pairs/effective count, coherence .8.
Weighted circular mean from observed GLS increments; angle-gradient
measurement variance and conservative empirical scatter; no held
gain truth. Forecast nearest anchor rotated over h, propagate full
GLS coefficient covariance and phase-fit variance (delta method).
Later prefix pairs estimate scalar nearest diffusion shared with
rotation, or rotated residual diffusion, separately from phase fit and
held anchor. Compare to nearest-mean comparator with the same later
prefix scalar fit; no 566/567 held score used. Weak second path and
both null paths correctly abstain. On easy static controls small
estimated rotations were still enabled; they did not pass strict
held controls. Unit checks: exact deterministic complex rotations,
zero path/phase abstention and derivative covariance.

| Arm | Strict sequence gate | Increased paired directional error (of 240) | Worst RMS change | Worst NLL change |
|---|---:|---:|---:|---:|
| Nearest scalar | 8/10 | 0 | reference | reference |
| Phase + nearest diffusion | 2/10 | 69 | +134.96% | +.35224 |
| Phase + rotation diffusion | 3/10 | 69 | +134.96% | +.34621 |

Six active sequences improve RMS (up to 43.88%); two active sequences
regress, most notably slow 5730102 (+134.96%, 18/24 larger projection
residuals). Only the latter phase covariance arm passes one active
fast sequence, both null sequences identical to baseline. Gate is
joint per-sequence no RMS or NLL increase, no direction absolute-error
increase, mean standardized residual squared in [.5, 2]. Do not
change thresholds after the observations.

## 576 — earlier-prefix transfer validation

Independent ten fresh seeds 5760001/2, 5760101/2, 5760201/2,
5760301/2, 5760401/2. Same fixed mechanism and strict held gate.
Train phase from first 20 GLS fits as 573; only known later prefix
anchors/targets 20–38, six **nonoverlapping** comparison pairs
(20,21), (22,24), (25,29), (30,31), (32,34), (35,38) at
1/2/3/4 increments. Validation scores whitened coefficient residuals
on common known fit-noise covariance (not waveform or latent gain
truth); compare nearest and rotation on both paths, require no larger
pair error, no increased aggregate path error or covariance-aware
coefficient NLL, and a strict improvement in at least one pair.
No held anchor or future score selected the gates. This is a
conservative history-only screen, not accepted process calibration;
coefficient validation log score does not model true process noise.

| Arm | Gate | Increased directional residuals | Worst RMS increase | Worst NLL increase |
|---|---:|---:|---:|---:|
| Nearest scalar | 7/10 | 0 | reference | reference |
| Ungated rotation + residual diffusion | 2/10 | 77/240 | +74.39% | +.16740 |
| Validation-gated rotation, else nearest | 7/10 | 11/240 | +4.93% | 0 |

Gate activates only one sequence (fast 5760201), and that held
sequence **regresses** RMS 4.93% with 11/24 directional increases
despite lower NLL -.0628. All nine other sequences fall back exactly;
the gated approach recovers no failed baseline sequence and cannot
pass the strict nondegradation gate. Do not label equal total gates
as validated transfer. Both null controls abstain and are unchanged.

## Reproduce, limitations and next test

[573](calibration573.py) · [576](calibration576.py) ·
[566–567 original calibration](calibration566-results.md).
Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, Linux x86_64,
single-thread BLAS. From research checkout:

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python -B tests/wid0_integrity/calibration573.py
    python -B tests/wid0_integrity/calibration576.py

Python CPU 0.42 and 0.47 s, not receiver cost. No raw archive,
full-blown panel, production changes, receiver CPU/RSS, native
architecture or interoperability checks. No breakthrough publication.
The phase fit is not a safe deterministic extrapolator under
nonstationary complex gain evolution, even with coefficient-history
validation and per-path weak/null abstention. Next distinguish
predictable phase rotation from unmodeled amplitude innovations
using a **bounded distributional** prior around the nearest mean:
freeze a causal, training-only circular phase uncertainty model
without mean displacement, propagate full fit covariance and
finite horizon-dependent process uncertainty, on new disjoint
easy/slow/fast/weak/null controls. Test calibrated tail coverage and
NLL under identical mean, plus strict existing per-sequence gate;
no selection on 573/576. If no meaningful transfer, keep nearest
and investigate independent known-prefix timing/secondary-path
observations on authorized fresh geometry only after native operator
validation, rather than tuning on disputed words. Do not rerun
566–576 panels. Carry outstanding native/evidence coverage gaps.
