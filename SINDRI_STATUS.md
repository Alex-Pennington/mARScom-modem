# Sindri DSP research

**December 26, 2026 · WID 0 558–559 — rejected history transfer and compatibility screen.**

Earlier agreement held out from the fit: adding an older word changed projection RMS 2.862170→2.694684 (-5.85%, 5350501) and 2.582481→3.807047 (+47.42%, 5411503). The latter also worsens Gaussian negative log score 1.446954→1.856417. Predicted SD shrank in all 16 paired directions; prior uncertainty was material. The subsequent older-only history screen inverted the wanted decisions, rejecting the transfer-pass history and accepting the fail. No disputed EOM payload/rival scored, no native acceptance or public-clone breakthrough. Retain factor two and all existing protections. [558–559 analysis, methods and next test](https://github.com/Alex-Pennington/mARScom-modem/blob/1f39236c92b13717d944272e0145fa9812830106/tests/wid0_integrity/calibration558-results.md).

**December 26, 2026 · Appendix C 557 — reject delivery candidate; preliminary diagnostic.**

One of the three 556 residual wrong first deliveries is now withheld, not repaired: 5561202 has a 16-bit suffix containing 11 ones in both passes. 5561001 and 5561102 remain wrong; even though B has a later marker, A-observation raw disagreement is 15.27% / 13.26%, above the existing 6% limit. On 48 new distinct waveforms, 557 changes **zero** non-CPU fields versus 556 across all 144 policy rows: per policy 29 clean exact, 3 wrong, 35 raw exact firsts. The three fresh B-only residuals (5571002, 5571201, 5571202) remain open. Compared with unmodified baseline, 556/557 gained 13 exact firsts and removed 14 wrongs with no paired loss, new wrong, extra clean, or following change; not additional improvement by 557. Following exact 26/27/28 of 40 per stock/direct/probe, 8 decoys excluded. All 12 shorter TX symbol sequences exactly match the longer first-codeword prefix. No full primary-49 replay, independent transmitter, live timing, RSS or native ARM64 validation. No breakthrough issue. [557 evidence, tests and decision](https://github.com/Alex-Pennington/mARScom-modem/blob/8d274b92253d94389d8113a775ce5d6a04bb1d9a/tests/sindri/85/boundary557-results.md).

## Next bounded experiment — Appendix C P0

Investigate the five remaining first-burst wrongs via competing physical endpoint/timing hypotheses, fractional sample and secondary-path consistency, preserving all 49 current probe-assisted primary recovery identities. WID 0 calibration 558–559 completed; return to independent earlier-word calibration after bounded Appendix C work, without repeating this panel.

## Appendix C unresolved follow-up

Five B-only later-marker cases remain wrong (two prior, three fresh); one short-suffix case is now withheld. Next use the competing physical endpoint hypotheses (mode sync/header versus continuation probe/data) with calibration only on earlier known symbols, and reconcile the selected B bit/block extent with A's physical timing. The identical first-codeword twins are negative controls for first-block-only decisions. No threshold relaxation. Require all 49 current probe-assisted primary identities (stock/direct 21/25), zero wrong firsts on old and fresh controls, no exact/raw losses, extra clean or changed following identities, independent waveform and relevant full regression/interoperability/cost checks. Historical audit findings and remaining evidence coverage are recorded in Research Continuation; no private inputs in Git.

## Previous 555–556 decision

**December 26, 2026 · Preliminary Appendix C integrity finding · No change to production**

All seven #85 wrong first-burst accepts are bit-exact prefixes truncated at embedded EOM. A global dense suffix rejection is unsafe: 49→49 probe following recoveries hides a paired loss and replacement gain. Transactional same-start repair/veto (555) removes all seven wrong first verdicts (two exact clean repairs, five vetoes), preserving **all 49/49** probe following exact identities and stock/direct 21/25. Across 168 frozen plus 40 fresh distinct cases, 26 wrong first verdicts→0 (5 repairs, 21 vetoes), no paired exact/raw exact losses or new wrongs. **Not a validated general fix:** 555 leaves seven wrongs in 32 zero-rich/boundary edge cases. Bounded one-block continuation (556) repairs 8/8 wrong AWGN and 2/5 wrong Poor cases on 32 different edge waveforms; three Poor wrongs remain, and the primary 49 identities have not been tested for 556. No breakthrough issue eligible. Public generator only, independent transmitter/native ARM64/live and controlled CPU/RSS unverified.

[555–556 evidence, deterministic reproduction and decision](https://github.com/Alex-Pennington/mARScom-modem/blob/1559610826e6b1fcd6e5612c6a291d9d53acdc8b/tests/sindri/85/eom555-results.md) · [Research history](https://github.com/Alex-Pennington/mARScom-modem/commits/sindri/dsp-research/)

## WID 0 unresolved calibration (P0)

Select disjoint archived earlier agreement triples with matched geometry and three-pass agreement (exclude the two 558 sequences and disputed outcomes). Freeze a leave-one-word-out nearest/two-history and history-adaptive uncertainty comparison from training-prefix innovations only. Compare directional errors, RMS, NLL, calibration and nondegradation on each sequence, including easy controls. Do not tune a threshold to 558/559 or score the disputed seven-bit rival until independent calibration passes. If archive unavailable, record dependency and advance backlog. Retain intact/twelve-bit omission controls, 5481005/6/7 and 5472003 null/guards, factor two, no live or production change, no pool job.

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

