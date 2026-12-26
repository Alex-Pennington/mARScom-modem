# Sindri DSP research

**December 26, 2026 · Preliminary diagnostic · No change to production**

On the frozen seven-bit rival, reproducing the native fractional clock, real-carrier image, filter and receiver interpolation reduced shared clean waveform squared residual energy by **99.07%** and difference residual by **99.31%** compared with timing552. At the same noisy lock the old weight gave an apparent rescue (+0.564), but matching the full real-noise predictive weight rejected it (−1.037). The twelve-bit deletion control remains wrong even with exact waveforms. There is no demonstrated delivery gain. Retain factor 2 and all integrity guards; do not remove projected prior uncertainty merely to rescue this case.

[Native operator 554 report and reproducible diagnostic code](https://github.com/Alex-Pennington/mARScom-modem/blob/ba7415733558d8462f1433442cee55a44db335c4/tests/wid0_integrity/operator554-results.md) · [Earlier timing rejection](tests/wid0_integrity/timing552-results.md) · [Research history](https://github.com/Alex-Pennington/mARScom-modem/commits/sindri/dsp-research/)

## Next experiment

Check predictive gain uncertainty on earlier agreed words without using the target outcome. Fit two older observable agreement words and forecast a later agreed word on 5350501 and 5411503, comparing one-word and multiword normalized directional residuals. Check the gain-kernel basis approximation over the expanded time interval before choosing/fixing its length. Return to the seven-bit rival only after the held-out calibration, with intact, twelve-bit omission controls, 5481005/6/7 and 5472003 null/guards. Exact geometry is diagnostic only; no live or production change. No new message panel or pool job.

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

- [#84 · 110A Viterbi survivor ring](https://github.com/Alex-Pennington/mARScom-modem/issues/84) reduced isolated decoder time by 30–44% in the original benchmark. A separate rebuild confirmed faster decoding and identical decisions. Whole-receiver latency remains open.
- [#85 · 110B Appendix C following-burst acquisition](https://github.com/Alex-Pennington/mARScom-modem/issues/85) increased clean exact recoveries from 32 to 56 of 72 paired simulations. Independent waveform testing remains open.

Both findings are scoped to the reported tests. Neither changes production defaults.
