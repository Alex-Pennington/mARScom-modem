# Sindri DSP research

**December 26, 2026 · Appendix C 564–565 — additional-block mechanism, preliminary diagnostic.**

Five B-only residuals have bit-exact later replay B **both blocks**, but all five wrong A B2s and the withheld sixth case's wrong A/B B2s pass the absolute earlier-pilot raw support screen. A fresh wrong B (53/6,912 bits) also passes; raw fit/relative rank not an integrity guard. Frozen single-first physical fallback resolves 8/8 fresh longer vs 7/8, +1 paired geometric gain, no loss, 0/8 false continuation, six short sync/two null abstentions; 8 correlated twins, not delivery evidence. Candidate-blind fixed prior-pilot FIR inversion gives 0/5 exact on five native-exact residual B2s, fresh B2 4/6 vs B 6/6; reject. Twelve prior native delivery rows unchanged outside CPU. [564–565 method and results](https://github.com/Alex-Pennington/mARScom-modem/blob/851ad81f9d0194e80b55aa60c5fd264a8588bb8b/tests/sindri/85/payload564-results.md).

**December 26, 2026 · WID 0 566–567 — synthetic path/horizon calibration rejected.**

No unused eligible matched prior archive or stronger SNR; public standalone guarded Walsh/FIR surrogate only (not actual WID 0). Full covariance and causal linear slope pass 4/10 and 0/10 vs scalar nearest 8/10; slope worst RMS +232.91%, 148/240 correlated absolute-error increases. On ten *new* distinct seeds pooled/shrunk path diffusion each 8/10 vs nearest 10/10, same mean but worse NLL on same fast and null controls (worst +.02182/.03293). No disputed EOM word scored. [566–567 fixture and results](https://github.com/Alex-Pennington/mARScom-modem/blob/da2b173e0945566e905c845af226b44d369c031f/tests/wid0_integrity/calibration566-results.md).

**December 26, 2026 · Appendix C 568–570 — forecast and inverse coverage limitations, preliminary.**

Same-support noncausal known-pilot bracket improves both oracle raw fit halves on all six prior B2 residuals and both fresh Poor controls, but 0/6 prior exact observed inversion; four fresh AWGN exact, two Poor wrong. Noiseless same-operator positive controls only 2/6 prior B2 exact and 5/6 fresh B2 exact (7/12 total) even with truth-synthesized input; coverage/conditioning beyond forecast. On three *new* deterministic exact-operator codewords, all 27 ideal-symbol conditions exact; both guarded inverse arms fail 3/3 two-omission controls even in well geometry. Near-null LS 6/6 exact at full/one omission vs ridge 0/6 (also in fixed low noise), yet LS fails all rank-loss and two-omission controls, so no acceptance. This is known operator/geometry diagnostic only, not live or native delivery. [568–569](https://github.com/Alex-Pennington/mARScom-modem/blob/ce89d3548a7f5d6f36199418c6678df32834ea26/tests/sindri/85/bracket568-results.md) · [570](https://github.com/Alex-Pennington/mARScom-modem/blob/411fc56bc094cf8ab1aabc9ad0a98233cc7549b9/tests/sindri/85/coverage570-results.md). No production/default change, frozen 49-primary replay, independent transmitter, native ARM64, full regression/interoperability or controlled receiver cost. No breakthrough issue.

**December 26, 2026 · WID 0 563 — history-adaptive calibration rejected; preliminary diagnostic.**

Five disjoint archived agreement prefixes, same matched geometry (two easier relative native-quality controls, no independent stronger-SNR geometry). Fixed two-history, scalar prior-variance inflation and discounted older history each pass only 1/5 frozen directional calibration gates; nearest comparator passes 3/5. Two-history shrinks all 40 directional variances; 4 RMS gains / 1 loss, worst +31.10%, NLL +0.70559, 8/20 increased absolute bit-direction residuals. Discounting oldest history mitigates worst RMS regression to +22.32% but still worsens bit-direction errors/NLL. Inflation alone over-inflates both active controls (z² .390/.454, worse NLL); k=1 other three. All scores are correlated waveform projections, not decoded errors. No disputed candidate scored, no delivery change, retain factor two. [563 report, method and next hypothesis](https://github.com/Alex-Pennington/mARScom-modem/blob/3e2fd3784e44b6a599425434a44ee9eadcbc4afa/tests/wid0_integrity/calibration563-results.md).

**December 26, 2026 · Appendix C 560–562 — preliminary physical extent evidence, no delivery change.**

Two selected B one-block markers coexist with A processing three blocks and a busy end ~1.43 s beyond the synthetic next-burst join. On 6 selected prior residuals, all physically continue past the early marker and all six bounded-replay B2 boundaries have held next-sync/header evidence. Fixed prior complex gain detects 0/6; split timing/phase detects 5/6. On 20 disjoint fresh waveforms, 561 vs 560 detects 9/10 vs 6/10 long continuations (3 paired gains, zero losses); zero false continuations on ten short controls (two noise-tail abstentions, one missing target-mode lock). The two-shape 562 forecast detects both selected remaining 561 misses, but on 12 *new* controls adds no fresh gain and abstains on all three AWGN long cases where 561 succeeds. Reject standalone 562; a sequential fallback remains unvalidated. Pilot support is not payload proof. All 12 targeted 561 and 4 targeted 562 receiver rows match their prior comparator's non-CPU fields. Five wrong first deliveries and one veto remain open; no 49-primary replay, native ARM64, independent transmitter, live, full regression/interoperability or controlled cost verification. [560–562 method and reproducible diagnostic report](https://github.com/Alex-Pennington/mARScom-modem/blob/274e64612178e073a90205f22399e18e63499bf4/tests/sindri/85/physical560-results.md).

**December 26, 2026 · WID 0 558–559 — rejected history transfer and compatibility screen.**

Earlier agreement held out from the fit: adding an older word changed projection RMS 2.862170→2.694684 (-5.85%, 5350501) and 2.582481→3.807047 (+47.42%, 5411503). The latter also worsens Gaussian negative log score 1.446954→1.856417. Predicted SD shrank in all 16 paired directions; prior uncertainty was material. The subsequent older-only history screen inverted the wanted decisions, rejecting the transfer-pass history and accepting the fail. No disputed EOM payload/rival scored, no native acceptance or public-clone breakthrough. Retain factor two and all existing protections. [558–559 analysis, methods and next test](https://github.com/Alex-Pennington/mARScom-modem/blob/1f39236c92b13717d944272e0145fa9812830106/tests/wid0_integrity/calibration558-results.md).

**December 26, 2026 · Appendix C 557 — reject delivery candidate; preliminary diagnostic.**

One of the three 556 residual wrong first deliveries is now withheld, not repaired: 5561202 has a 16-bit suffix containing 11 ones in both passes. 5561001 and 5561102 remain wrong; even though B has a later marker, A-observation raw disagreement is 15.27% / 13.26%, above the existing 6% limit. On 48 new distinct waveforms, 557 changes **zero** non-CPU fields versus 556 across all 144 policy rows: per policy 29 clean exact, 3 wrong, 35 raw exact firsts. The three fresh B-only residuals (5571002, 5571201, 5571202) remain open. Compared with unmodified baseline, 556/557 gained 13 exact firsts and removed 14 wrongs with no paired loss, new wrong, extra clean, or following change; not additional improvement by 557. Following exact 26/27/28 of 40 per stock/direct/probe, 8 decoys excluded. All 12 shorter TX symbol sequences exactly match the longer first-codeword prefix. No full primary-49 replay, independent transmitter, live timing, RSS or native ARM64 validation. No breakthrough issue. [557 evidence, tests and decision](https://github.com/Alex-Pennington/mARScom-modem/blob/8d274b92253d94389d8113a775ce5d6a04bb1d9a/tests/sindri/85/boundary557-results.md).

## Next bounded experiment — P0 Appendix C

564–570 completed; no repeat. Next P0 #85: use distinct deterministic model-matched codewords/operators with guarded support and fixed one/two-frame omissions to test observable-singular-subspace soft symbol marginal evidence with propagated covariance and explicit nullspace uncertainty rather than hard erasure or ridge point estimates. Require exact noiseless controls, no paired control loss; then new targeted final-known-pilot instrumentation only if needed and disjoint Poor/AWGN terminal/longer/decoy/noise controls; no raw disagreement relaxation. Alternate with WID 0 phase-rotation calibration below. No large local panel or pool submissions.

## Appendix C unresolved follow-up

Five wrong first accepts and the one veto remain unresolved. Later replay B exact on five, but raw support also admits wrong A and fresh wrong B. Noncausal bracketing is evidence of channel evolution, not admissible payload support. Follow 570 next experiment, reconcile selected B extent with A busy interval and held sync independently. Keep guard unchanged. Require all 49 primary probe identities (stock/direct 21/25), zero wrong firsts, no paired exact/raw losses, new wrong, extra clean or changed following identities, and full regression, independent transmitter, native architectures, interoperability and controlled cost checks. No diagnostic gain is delivery gain.

## Previous 555–556 decision

**December 26, 2026 · Preliminary Appendix C integrity finding · No change to production**

All seven #85 wrong first-burst accepts are bit-exact prefixes truncated at embedded EOM. A global dense suffix rejection is unsafe: 49→49 probe following recoveries hides a paired loss and replacement gain. Transactional same-start repair/veto (555) removes all seven wrong first verdicts (two exact clean repairs, five vetoes), preserving **all 49/49** probe following exact identities and stock/direct 21/25. Across 168 frozen plus 40 fresh distinct cases, 26 wrong first verdicts→0 (5 repairs, 21 vetoes), no paired exact/raw exact losses or new wrongs. **Not a validated general fix:** 555 leaves seven wrongs in 32 zero-rich/boundary edge cases. Bounded one-block continuation (556) repairs 8/8 wrong AWGN and 2/5 wrong Poor cases on 32 different edge waveforms; three Poor wrongs remain, and the primary 49 identities have not been tested for 556. No breakthrough issue eligible. Public generator only, independent transmitter/native ARM64/live and controlled CPU/RSS unverified.

[555–556 evidence, deterministic reproduction and decision](https://github.com/Alex-Pennington/mARScom-modem/blob/1559610826e6b1fcd6e5612c6a291d9d53acdc8b/tests/sindri/85/eom555-results.md) · [Research history](https://github.com/Alex-Pennington/mARScom-modem/commits/sindri/dsp-research/)

## WID 0 unresolved calibration (P0)

563 matched archive exhausted; 566–567 public small surrogate path/horizon covariance and slope rejected. Next separate predictable per-path phase rotation from random innovations: estimate phase increments with GLS uncertainty only in training prefix, abstain on weak/null geometry, freeze causal complex rotation forecast and propagate uncertainty. Compare with nearest on new disjoint easy/fast/weak/null controls, no per-sequence RMS/NLL/directional regression, calibrated uncertainty; if passed adapt/verify newly pinned native forward/noise operator and actual earlier agreement before disputed rivals. Carry historical metadata/raw gaps only. Retain intact/twelve-bit omission controls, 5481005/6/7 and 5472003 null/guards, factor two and all integrity protections. No new pool job.

## Native operator 554

The native fading replay verified the raw and sampled differences to relative L2 below 2e-8. The widely-linear real basis uses the same complex gain for both carrier images, not independent image parameters. The actual real noise covariance matches a direct impulse Gram to 1e-12. Seven-bit omission 10 pair/delta squared whitened residual energies changed .317622/.070969 → .00295343/.00048791. The frozen-weight positive noisy margin becomes negative under both matched circular and real covariance. The prior gain uncertainty contribution changes the sign even for exact waveforms. Eight paired noise-only draws generated no wrong signs in either direction for the four fixed contrasts; this does not establish delivery rates or independent fading coverage. The actual twelve-bit omission 12 has negative exact-waveform margin under both the old and new noise weights. All five diagnostic scripts ran locally; their private archived synthetic fixture is not in Git. No new null test or native cost claim. [Detailed method, controls, limitations and next steps](https://github.com/Alex-Pennington/mARScom-modem/blob/ba7415733558d8462f1433442cee55a44db335c4/tests/wid0_integrity/operator554-results.md).

## Calibration 553

Starting revision 858d709. Compare the native C++ clock, analytic transform, audio filter and matched receiver with an independent NumPy/SciPy reconstruction. The harness extracts the two native receive functions and supplies their nominal constants. It implements the zero-frequency-offset fractional read separately. Use a shaped impulse and two seeded 1,280-chip bipolar sequences, a static path, +20 ppm, 9,600 Hz sampling, 1,800 Hz carrier and 450–2,550 Hz audio filtering. No fading or noise. Measure L2 error divided by the linearly sampled reference norm. Fit one complex scalar separately for each alternative.

| Offset in samples | Cubic RX, sequence 1 / 2 | Image omitted, sequence 1 / 2 |
|---|---:|---:|
| 0 | <0.000001% each | 0.1047% / 0.1048% |
| 0.25 | 1.351% / 1.445% | 0.0717% / 0.0728% |
| 0.50 | 1.801% / 1.927% | 0.0560% / 0.0577% |

Maximum absolute clock discrepancy was below 8.1e-10 and baseband discrepancy below 1.61e-9. The complete reconstruction had relative error below 7e-10 on all nine checks. These are deterministic component checks. The historical private fixture was unavailable for this run. The cubic comparison changes only the final sampling step and does not reproduce the entire combined-pulse approximation.

Run from the repository root on the research branch with `OPENBLAS_NUM_THREADS=1 python tests/wid0_integrity/operator553.py`. Tested on Linux x86_64, GCC 14.2, Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0, seed 553.

## Release decision

The [endpoint study](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39) failed its acceptance rule. Both architectures reported 709/709 tasks, with 108 gains, one exact delivery replaced by a wrong delivery and 59 unexplained disagreements among 144 shared cases. Independent verification still requires private exports. No new fleet jobs requested.

## Verified research findings · December 26, 2026

[Public reproduction and implementation kit for #84 and #85](tests/sindri/README.md) · Run `python3 -B tests/sindri/run.py all --quick` from the repository root.

- [#84 · 110A Viterbi survivor ring](https://github.com/Alex-Pennington/mARScom-modem/issues/84) reduced isolated decoder time by 30–44% in the original benchmark. A separate rebuild confirmed faster decoding and identical decisions. Whole-receiver latency, CPU/RSS, and the two common-baseline receiver failures remain open; subsequent fresh public replay confirmed 30/30 whole/stream outputs identical and 59.5–80.6% isolated decoder time reduction in that environment.
- [#85 · 110B Appendix C following-burst acquisition](https://github.com/Alex-Pennington/mARScom-modem/issues/85) increased clean exact recoveries from 32 to 56 of 72 paired simulations. The current public source first/following study gives 21/25/49 clean following exact (stock/direct/probe), not the historical 32→56; subsequent public-clone audit reproduced both scoped configurations. First-burst integrity remains open as above; independent waveform testing remains open.

Both findings are scoped to the reported tests. Neither changes production defaults.

