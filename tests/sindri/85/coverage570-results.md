# 570 — guarded FIR coverage / regularization controls

**Decision (2026-12-26):** Coverage and inversion formulation independently
limit exact 6400S codewords even on noiseless known operators. Fixed ridge
and the hard-erasure truncated LS control are not accepted receiver
changes. The next mechanism is uncertainty-aware observable-subspace
soft evidence, not a raw guard relaxation.

## Frozen diagnostic

New 3 deterministic public TX codewords (seeds 5700001–5700003, 6,912
random information bits, native variant-0 TX map/FEC), each paired with
three known 13-tap half-rate FIR geometries, 9 frames and 499 guarded
raw data samples per frame exactly as 564. No acquired waveform, raw
archive, EOM, native receiver or previous study panel. Geometry: well
conditioned observed part, near-null frequency response, exact rank
loss; ranks 252/251/250 respectively of 256 columns on guarded support
(all missing edge/subspace directions, not actually full-column rank).
Test full 9 observed frames and fixed omission of last one or two
frames, with three paired codewords per geometry/support. Three payload
draws reused across geometry/support; 27 conditions, not 27 independent
trials. Compare:
- ideal known mapped constellation-symbol max-log LLR (0.02 nominal
  variance), explicit missing-frame erasures;
- 568 fixed ridge/weak-gain erasure on noiseless H x;
- unregularized truncated SVD (fixed relative 1e-8 rank tolerance,
  erase diagonal identifiable gain <= .999, actual thermal covariance)
  on same noiseless H x;
- same ridge/LS on H x plus fresh fixed complex Gaussian noise
  (RMS .02 before inversion), same paired noise for both. Known exact
  operator and thermal variance are scorer controls, not receiver data.

Falsification thresholds: exact ideal and all inverse full-coverage
codewords, preserve exact on omissions where ideal remains exact;
no tuning to observed 569 or 570 errors. No change to native FEC.
All 27 ideal-positive controls are exact.

| Geometry / omitted frames | Ideal | Ridge noiseless | LS noiseless | Ridge noisy | LS noisy |
|---|---:|---:|---:|---:|---:|
| Well / 0 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Well / 1 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Well / 2 | 3/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| Near-null / 0 | 3/3 | 0/3 | 3/3 | 0/3 | 3/3 |
| Near-null / 1 | 3/3 | 0/3 | 3/3 | 0/3 | 3/3 |
| Near-null / 2 | 3/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| Rank-loss / 0 | 3/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| Rank-loss / 1 | 3/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| Rank-loss / 2 | 3/3 | 0/3 | 0/3 | 0/3 | 0/3 |

Two-frame omission alone does **not** cause failure in the three ideal
codewords. Yet guarded inversion fails all three even in well geometry
(206–367 bits LS/noiseless, 449–723 ridge/noiseless); missing edge
directions erode usable code information beyond the frame erasures.
Near-null full/noiseless ridge errors 5–153; with one omission
674–1,389. LS recovers all six of those codeword controls (also at the
small fixed noise) but loses all two-omission controls (364–511 errors).
The exact-rank-loss operator causes the conservative LS gain mask to
erase all symbols; not evidence of an unavoidable decoder failure
under all estimators. Ridge leaves ~2,259 symbols of 2,304, but all
three full noiseless words wrong (66–221 errors). At two omissions,
~1,750–1,757 usable symbols in ridge; the ideal 1,792 are exact. These
results explain why some 569 noiseless control failures persist with
apparently good raw fit or nominal frame count: frame coverage,
regularization bias and information lost at edges matter jointly.
They do not isolate the relative contributions on specific real raw
residuals or establish that LS can replace native A/B.

## Reproduce and next test

[coverage570.py](coverage570.py) uses full native public TX-map/FEC source
and the 565 compiled decoder; see [564–565](payload564-results.md)
and [568–569](bracket568-results.md) for pinned dependencies. No raw
traces read for 570. From a checkout root, after building the decoder:

    export PYTHONPATH="$PWD/tests/sindri/85"
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B tests/sindri/85/coverage570.py --root "$PWD" --out /tmp/sindri570 --decoder /tmp/sindri565/decode565

Linux x86_64, GCC 14.2, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0.
Diagnostic only; no fresh full-clone/regression/delivery acceptance,
independent transmitter, ARM64, live or controlled resource measurement.
No breakthrough issue, no production/default or guard change.

Next P0 Appendix C: retain guarded observation support. Explore soft
symbol marginal evidence using the observable singular subspace and
propagate covariance/uncertainty for partially identifiable columns
rather than hard erasing or ridge point estimates; include an explicit
nullspace term (do not imply recoverability of unobservable directions).
Freeze on separate fresh deterministic codewords/operators, exact ideal
and shared one/two-frame omission, then held realistic Poor/AWGN with
new final known-pilot support. Demand correct noiseless model-matched
controls and preserve exact/no-new-wrong on matched observed controls
before any native decoder/guard experiment. No whole-panel rerun.
Retain 49 frozen recovery identities and all integrity protections.
Alternate with WID 0 566–567 causal phase-rotation calibration, not
disputed EOM target.
