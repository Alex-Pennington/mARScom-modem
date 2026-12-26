# 563 — disjoint earlier agreement innovation calibration

**Decision (2026-12-26): reject two-history transfer, scalar gain-variance
inflation and innovation-discounted history as replacements for the previous
word.** No disputed word/rival was scored. Do not relax factor two or any
integrity guard. The conditional waveform predictor and predictive uncertainty
remain open. This diagnostic is not delivery evidence or a public-clone
breakthrough.

## Controls and frozen test

Follow [558–559](calibration558-results.md) using the original 554/558
authorized archived synthetic workspace, fixed lock/forward operator and
same baseline. Select all distinct archives excluding both 558 sequences,
same physical settings (75 Hz, +20 ppm, zero relative secondary dB,
450–2550 Hz, dual path), negative measured lag and 2,496-sample grids.
Use contiguous three-pass agreement from B0 through the held word; B1/B2
predict B3, or B0/B1 predict B2 if the former eligible prefix is missing.
No later disputed target, associated outcome, transmitted payload label,
or held residual used to choose the archive or fit. Five disjoint archived
waveforms qualify (four B1/B2→B3, one B0/B1→B2). All are the same -3 dB,
1 ms synthetic geometry, so the two highest training-native-quality prefixes
serve only as easier *relative* controls, not an independent easy-channel
or higher-SNR panel. No raw data or identifiers published. Prior archive
geometry/digest verification uses deterministic reference replay but the
reference/noise realization never enters the predictor. All previous
operator/covariance, 192 half-rate edge guards, 20 columns, cross-word
separation and 0.0005 noise diagonal load are retained.

For each oldest→recent history-only innovation, use the oldest word's scale
and path power. Calculate the eight fixed complex-waveform projection
residuals e with prior contribution g and directly propagated observation
plus training-noise variance n. Freeze
`k=max(1, sum(e²-n)/sum(g))`. This training-only method-of-moments multiplier
does not shrink uncertainty. All held arms use nearest training word scale
and power, identical fixed bit directions 3/12/21/30 and four phase spans
derived from the *nearest* forecast and observed held agreement, not held
residual. Compare on the exact same projections:

1. Previous-word (nearest) model.
2. Fixed two-history model of 558.
3. Innovation-inflated nearest prediction: unchanged mean, variance
   observation + estimated gain-prior component multiplied by k.
4. Innovation-discounted older history: weight oldest training map and
   normal contribution by 1/k, nearest by 1; propagate both weighted maps
   through exact noise covariance. Inflate gain-prior component by k and
   floor each directional variance at uninflated nearest variance.

Gate frozen for each sequence: held RMS no worse than nearest; mean z² in
[0.5,2]; Gaussian predictive NLL no worse than nearest; no increased
absolute residual on any of the four fixed bit-change directions. These
are waveform-projection residuals, not decoded bit errors or independent
trials. For a material improvement, require genuinely improved performance
and all sequences passing (the nearest comparator itself is not proven
calibrated). No retrospectively choosing a best arm per waveform.

## Results

Anonymous control IDs in training-prefix native quality order; C4/5 are
the easier relative controls. RMS and mean z², same eight correlated
directions, by arm (nearest, two, inflated nearest, discounted two):

| Control | Innovation k | Nearest RMS / z² | Two RMS / z² | Inflated nearest RMS / z² | Discounted two RMS / z² |
|---|---:|---|---|---|---|
| C1 | 1 | 4.943 / 3.080 | 4.186 / 2.248 | 4.943 / 3.080 | 4.186 / 2.145 |
| C2 | 1 | 2.335 / .730 | 2.052 / .605 | 2.335 / .730 | 2.052 / .555 |
| C3 | 5.064 | 3.561 / 1.323 | 4.668 / 2.843 | 3.561 / .390 | 4.355 / .759 |
| C4 | 1.698 | 3.361 / .651 | 3.320 / .559 | 3.361 / .454 | 3.259 / .398 |
| C5 | 1 | 2.648 / .483 | 2.558 / .629 | 2.648 / .483 | 2.558 / .552 |

| Comparison vs nearest | Fixed two | Inflated nearest | Discounted two |
|---|---:|---:|---:|
| RMS gain/loss/tie (5) | 4/1/0 | 0/0/5 | 4/1/0 |
| NLL gain/loss/tie (5) | 3/2/0 | 0/2/3 | 3/2/0 |
| Bit-direction abs-error increases (20 correlated directions) | 8 | 0 | 8 |
| Sequences with bit-direction increases (5) | 3 | 0 | 3 |
| z² interval passes (5; nearest 3) | 3 | 1 | 3 |
| All diagnostic criteria passes (5; nearest 3) | 1 | 1 | 1 |

Fixed two-word predicted variance shrinks in all 40 paired directions.
Worst control C3: RMS +31.10%, NLL +0.70559 and four of four bit-direction
errors worse. Innovation discount reduces the RMS regression to +22.32%
and makes mean z² .759, but NLL still +.24996 and all four bit-direction
errors regress. It does not make the wrong mean reliable. Inflated nearest
never changes the mean and in both active controls over-inflates (z² .390 /
.454, NLL +.14549 / +.07582); one of these is a relatively easier control.
In the other three controls k=1; unchanged mean and variance are not a gain.
Both history arms also worsen an easier control's projected bit errors and
other easier control's NLL. All candidate gates pass only C2. CPU 55.88 s
across the five sequences (diagnostic, not live receiver cost).

## Reproduction and decision

[calibration563.py](calibration563.py) extends the 558 diagnostic using the
same pinned workspace and dependencies, Linux x86_64, GCC 14.2, Python
3.12.16, NumPy 2.3.5 and SciPy 1.17.0.

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B calibration563.py

Output is for the authorized private synthetic archive; the raw capture,
per-seed identities, receiver and truth records, and logs are not included
or needed to read this aggregate decision. No new generator or large panel,
no public clone reproduction (private archive dependency). Completed all
five choices without missing results; no independent stronger-SNR geometry
on this archived matched prefix selection. Negative result, not a breakthrough.
No disputed EOM candidate was scored or modified, and no cluster jobs started.

## Next hypothesis and priority

The scalar recent innovation is not a dependable next-word transfer
calibration; large errors can occur after apparently nominal training
innovation (C1), and large training innovation can lead to over-inflation
on the following word (C3/4). Do not tune a cutoff, multiplier or kernel
against these five outcomes. Test **horizon- and path-dependent calibration**
rather than a single innovation scalar: use only training-prefix guarded
subword blocks at fixed gap lengths to estimate local path-specific
prediction error/variance, with FIR support gaps and path-correlated noise;
compare nearest and a horizon-specific predictive covariance on freshly
disjoint earlier-agreement synthetic data, include strong/easy and null
controls in different geometries, preserve bit-direction signs/errors and
RMS/NLL/calibration per case. Fit neither the disputed target nor evaluation
controls; no chosen per-case post-hoc fallback. If sufficiently disjoint
archive unavailable, prepare a *small* deterministic public synthetic
calibration fixture (not another large delivery panel) and record geometry
limitations. Do not reopen the disputed rivals until pre-target calibration
and frozen acceptance pass.

After this bounded WID 0 turn, resume P0 Appendix C unresolved payload
integrity from 560–562: both early continuation and later sync can hold while
additional B payload is wrong. Evaluate re-encoded additional-block
hypotheses on held raw data with prior known pilot channel calibration,
and use new disjoint true terminal/longer identical-prefix controls to
evaluate sequential physical fallback without relaxing existing A raw
guard. Preserve all 49 current probe-assisted primary recovery identities.
