# 568–569 — bracketing isolates forecast error; inversion still fails

**Decision (2026-12-26):** Within-frame channel evolution materially
degrades the prior-pilot fixed prediction in 564/565. Deliberately
noncausal bracketing of the data by known pilots improves physical
prediction, but fails exact decoding on the same observed samples.
The noiseless control isolates an additional coverage/conditioning
limitation in the inversion. Reject this formulation; do not relax the
existing A cross-pass guard, modify delivery, or infer an independent
payload validation from a high raw fit.

## 568 same-support bracketing diagnostic

Follow 564–565; no new waveform run. Reuse all relevant existing guarded
499 T/2 raw sample arrays. The shape estimated on the *next* known pilot
is available in the trace as the following frame's prior shape. This is
strictly a noncausal offline diagnostic, not the causal 564 metric, not
a deployable or accepted guard. Anchor prior/following fits at their
known pilot centers, 287 symbols apart. Align integer bases on the prior
raw grid, refuse shifts >4 half-rate samples or >10% shifted tap energy
outside the original 13-tap support, use linear complex tap interpolation.
Require earlier full and split train/held fit >=.4 and following full
fit >=.4. Never fit to held payload or TX truth. Compare prior and
bracket on exactly the same frames and supports; last frame of each
block has no following shape in this export and is consistently absent.
Use same fixed ridge, gain erasure and fit-based variance floor for
each independent inversion, shared approximate scale = mean column
energy on guarded support. No change to 565's prior-only results.

| Selected B2 replay | shared frames of 9 | true codeword prior half reduction | true codeword bracket half reduction | observed FIR inversion errors prior → bracket |
|---|---:|---:|---:|---:|
| 5561001 | 8 | .927 / .817 | .953 / .959 | 3,286 → 1,262 |
| 5561102 | 7 | .938 / .832 | .959 / .956 | 3,470 → 3,444 |
| 5561202 (withheld) | 7 | .932 / .891 | .941 / .943 | 3,441 → 3,381 |
| 5571002 | 8 | .929 / .894 | .938 / .939 | 3,145 → 2,339 |
| 5571201 | 8 | .935 / .898 | .940 / .937 | 3,343 → 2,731 |
| 5571202 | 7 | .921 / .851 | .937 / .945 | 3,308 → 3,378 |

Both halves of the *oracle* waveform forecast improve in all six
residuals, especially late-frame reduction; 5/6 inversions reduce bit
errors and 1/6 worsens. None is exact. The five B-only native replay
words were all exact per 564; the 5561202 native B2 was wrong and still
not repaired. On the six observed B2 replay controls from 564, four
AWGN remain exact, both Poor remain wrong (prior→bracket 3,477→3,282
and 3,396→3,238 bits respectively). Both halves of the true waveform
prediction improve for the two Poor controls (.851/.426→.935/.938 and
.904/.848→.918/.926). These are previously observed controls reused
for *different* diagnostic computation, not fresh holdout acceptance.
Two fresh longer twins had no B2 replay in the export and are excluded,
not counted as losses. No new waveform panel justified for this failed
formulation.

## 569: noiseless model-matched positive controls

Falsify the proposition that the remaining decoding failure is entirely
the channel forecast/noise: on exactly the same matched frames, generate
a synthetic *noiseless* model output H x from actual scorer-only TX symbols
with each model (prior or bracket). Do not supply this to the native RX
or use it for candidate selection. Same conditioning, ridge, erasure
support, approximate LLR and FEC. Compare against observed bracketed
decode. This is an oracle test of coverage/conditioning, not a received
waveform or payload-integrity gain.

| Selected B2 replay | observed bracket errors | noiseless bracket errors | noiseless prior errors |
|---|---:|---:|---:|
| 5561001 | 1,262 | 0 | 0 |
| 5561102 | 3,444 | 579 | 396 |
| 5561202 | 3,381 | 1,169 | 1,514 |
| 5571002 | 2,339 | 23 | 23 |
| 5571201 | 2,731 | 0 | 0 |
| 5571202 | 3,378 | 1,054 | 783 |

Only 2/6 prior selected B2 noiseless controls exact under either model
despite perfect model-matched data; 4/6 fail, including the 23-bit
failure with 8/9 frames. Qualified shared frames 7–8, usable raw
symbol decisions 1,752–2,013 of 2,304 (prior/bracket), maximum condition
number across held frames 177–810; conditioning alone is not a
monotone decoder predictor. Four AWGN fresh B2 controls are exact
for both model-matched arms (despite very large condition numbers);
one Poor 8-frame control is noiseless-exact while the other 7-frame
control is not (625 bracket / 585 prior errors). In total 7/12
noiseless B2 exact, only 4/12 observed bracket exact. This proves
that loss from missing frames/regularization/LLR/conditioning must
be resolved before attributing all remaining errors to physical
forecast. It does not uniquely attribute loss to any one of those.

## Reproduce

Use the verified public 564 captures and 565 compiled decoder (see
[payload564-results.md](payload564-results.md)). The 564 parser now
preserves the emitted raw coordinate base for the 568/569 computation;
same 564 score path and strict deduplication. No new raw data.

    export PYTHONPATH="$PWD/tests/sindri/85"
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B tests/sindri/85/bracket568.py --traces /tmp/sindri564 --decoder /tmp/sindri565/decode565 > /tmp/sindri568.jsonl
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B tests/sindri/85/oracle569.py --traces /tmp/sindri564 --decoder /tmp/sindri565/decode565 > /tmp/sindri569.jsonl

Linux x86_64, GCC 14.2, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0.
No private data, raw captures, or decoded payloads in Git. No independent
transmitter, ARM64, full regression/49 frozen primary replay or controlled
CPU/RSS, no delivery change or verified breakthrough.

## Next test

Before tuning any temporal channel forecast, separate the missing last
frame and qualification erasures from regularization/LLR inversion.
Use model-matched known synthetic B2 symbols, all 9 frames with exactly
the shared raw geometry, controlled omission of one/two frames and
independent symbol/noise controls. Where an exact shape is absent in
564, instrument only the necessary final known pilot/geometry on
targeted residuals, not whole panels. Compare unregularized/regularized
conditioned inverse, known exact data/noiseless LLR and true noise
propagation; require exact codeword reconstruction in noiseless
full-coverage and early/late holdouts, no oracle-only acceptance.
If the frontend passes these controls, a causal pilot-only time-varying
predictor (not the noncausal bracket) can then be validated on disjoint
Poor/AWGN terminal/longer same-prefix joins, decoy/noise controls.
Preserve A raw disagreement guard, factor-two integrity, all 49 current
probe-assisted identities; zero new/remaining wrong and exact losses,
independent transmitter, native architectures, regression/interoperability,
CPU/RSS before any release. Do not reopen WID 0 disputed rivals; alternate
with the next 566–567 phase-rotation calibration as priorities permit.
