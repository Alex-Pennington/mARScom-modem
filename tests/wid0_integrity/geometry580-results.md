# 580 — native known-chip forward geometry validated; prospective gate rejected

**December 26, 2026 · preliminary component diagnostic.** Stop the
tested timing/path selector as a delivery rule. The public fresh fixture
matches native C++ component outputs, so the subsequent failure is not
attributable to the tested clock/mixer/filter implementation. A wrong
off-grid geometry survives earlier validation and worsens one held
direction despite large RMS/NLL improvement. Preserve nearest
prediction, factor two, existing guards, and no disputed EOM scores.

## Geometry and matched operator

Tested source blobs at research baseline 43524f414214b29c038a5d56d89a5f832c010c21
and unchanged at later documentation fast-forward:
`appd_rx.h` 11793036b75ba1715411769019ed0314697055d8,
`appd_walsh.h` 32dd81b928182126e69937fdc50982e492e21496,
`appe_channel.h` 132259b6e90a07579eff7809936d12fa7ce72566.
Compile real native receive SRRC/mixer and literal `Rx::at` sampling
body, native 159-cell scrambler/Walsh mapping (selftest), native
clock resample, analytic, real audio bandpass. Generate 26 known
32-chip Walsh symbols on 4,096 samples at 9,600 Hz with 256-sample lead,
+75 Hz carrier error, 450–2550 Hz order-8 per-edge filter, signed
clock ±40/20 ppm and integer second-path delays. Path gains constant
over each recording, in raw analytic signal before real mixer/filter.
Use separately implemented Python SRRC, Walsh/tri-scrambler, planar
phase, sinc/Kaiser clock, padded Hilbert, real-image channel basis,
Butterworth and actual linear sampled/derotated RX. True static
coefficients and delay are used **only** by the known-chip generator
and scored afterward; search has frozen candidate grid. This
exercises the actual native signal-processing components, not full
native `appe::apply` fading or the WID 0 decoder/acquisition. No coding,
previous decoded agreements, EOM, private fixture or field waveform.

Three windows of 96 complex chips, common fixed acquired-grid offset
+.25 samples, starts 512/1536/2816, first known training, separate
second known validation, third held. The actual real pre-filter
Gaussian noise impulse mapping gives all covariances including
training/validation/held cross correlation of the shared IIR and
matched filter. Verify against a direct independent Gaussian input
at 1e-10 absolute tolerance. Inject explicit per real sampled output
variance 1e-7 as a loading/noise term. Propagate exact GLS fit covariance
and the cross terms into forecast covariance; do not assume separated
windows exactly independent. Full 2 or 4 real unknown gain
coordinates, one complex gain per path in both carrier images.
Independent Python versus native C++ maximum absolute differences
over all ten new generator configurations:

| Stage | Max difference |
|---|---:|
| Known-chip TX | 5.99e-13 |
| Clock/analytic paths/real mixer plus same supplied noise | 2.46e-10 |
| BPF + native matched baseband | 3.38e-10 |
| Native fractional sampled/derotated output | 2.84e-10 |

All below predeclared 1e-7 absolute limit; no private inputs.

## Prospective candidate and controls

Ten independent deterministic seeds in [geometry580.py](geometry580.py).
Nearest comparator fixed nominal 0 ppm and 8-sample secondary, actual
training GLS gains. Candidate search first training window only,
clock {-40,0,+40} ppm × delay {single,2,8,19} samples. Penalize first
training SSE by 2 per real parameter, require measured per-path
gain² / trace(fit covariance) >=9 for every present path; null has
no eligible candidate. No estimated true gains or true geometry
in estimator. Independent known validation accepts candidate only
if selected different from baseline, no worsened direction or RMS/NLL,
mean z² [.5,2], strict NLL improvement. Otherwise baseline, including
in null cases. Eight fixed correlated real/quadrature directions over
four spans, all based on nominal prediction, shared across arms in
each validation/held window. Same strict held gate. No post-hoc
model selection or adjustment.

| Seed / stratum | Truth ppm, delay | Training-selected | Earlier validation activates | Held nominal / selected RMS | Held selected direction increases (of 8) | Strict held nominal / gated |
|---|---|---|---|---:|---:|---|
| 5800001 nominal | 0,8 | 0,8 | no | .0357/.0357 | 0 | pass/pass |
| 5800101 dual | +40,19 | +40,19 | yes | .6862/.0622 | 0 | fail/pass |
| 5800102 dual | -40,19 | +40,19 | no | .5452/.5661 | 3 | fail/fail |
| 5800201 close | +40,2 | +40,2 | no | .4930/.0403 | 0 | fail/fail |
| 5800202 off-grid close | +20,3 | +40,2 | yes | .5141/.1371 | 1 | fail/fail |
| 5800301 single | -40,single | -40,single | no | .3132/.0712 | 0 | fail/fail |
| 5800302 single | 0,single | 0,single | no | .1272/.1270 | 5 | pass/pass |
| 5800401 weak secondary | +40,19 | +40,single | no | .3471/.1383 | 2 | fail/fail |
| 5800501 null | 0,single | nominal fallback | no | .1174/.1174 | 0 | pass/pass |
| 5800502 null | +40,8 (zero gain) | nominal fallback | no | .1455/.1455 | 0 | pass/pass |

Strict gate: nominal 4/10, ungated selected 5/10, gated 5/10.
Gated +1 strict pass, no nominal strict-pass loss, but **one held
direction regression** in 5800202 after validation, making selector
unacceptable under per-control no-regression rule. The other active
case 5800101 reduces RMS 90.93% and NLL 67.1696, but it is one
model-matched static known-chip condition. The off-grid active case
reduces RMS 73.33% and NLL 3.8272 but is still an adverse projected
residual control. Both nulls have 0 eligible candidates and fall
back exactly. Training confuses sign of clock on 5800102 and
selects single for weak 5800401; even exact grid match may be
over-conservatively rejected by validation. No delivered-bit,
rare-event, native fading, uncertain lock or actual WID 0 acceptance
claim from 80 correlated directional scores. No threshold tuning.

## Reproduce and next action

Linux x86_64, GCC 14.2.0, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0.
Public known-chip generator, no raw output committed, scratch native
helper automatically built from public checkout and discarded:

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B tests/wid0_integrity/geometry580.py --root "$PWD"

Expected 10 sequence lines plus CPU (~4.67 Python CPU seconds; excludes
native external compile/run, not receiver cost). All component comparisons
pass; candidate **reject**. No regression, native ARM64, live or independent
transmitter verification; no public breakthrough.

Next WID 0: geometry source equivalence is no longer the immediate
blocker on this fixture. Single contiguous 96-chip earlier anchor
has insufficient clock leverage; a stronger earlier multi-window
geometry fit is falsifiable on disjoint known-chip controls with
two **separated** training windows spanning more time than one,
new validation and held windows, same real-noise cross-covariance
and strict gates, with continuous/off-grid drift and weak/null.
Check condition/rank and profile ambiguity on training only.
No selection on 580 outcomes, no repeated panel, no EOM rival.
If the gate still loses direction accuracy, stop this geometry
hypothesis and advance the next P0 integrity mechanism (I01/I02/I03)
using archived cases with independently verified exact earlier blocks.
