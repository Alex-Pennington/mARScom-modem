# Sindri DSP research

**December 26, 2026 · Preliminary finding · No change to production**

The receiver model should reproduce native linear interpolation before we judge its timing estimates. On two synthetic sequences at a half-sample offset, cubic interpolation left **1.80% and 1.93% relative waveform error** after fitting one complex gain. Omitting the carrier image alone left **0.056% and 0.058%**. At integer positions the cubic mismatch disappeared. This identifies a modeling error worth isolating. It does not establish a change in payload delivery, sensitivity or interoperability.

[Calibration code at 85714dd](https://github.com/Alex-Pennington/mARScom-modem/blob/85714dd5baa15481e5a8bc82e959a959e10871ee/tests/wid0_integrity/operator553.py) · [Earlier timing rejection](tests/wid0_integrity/timing552-results.md) · [Research history](https://github.com/Alex-Pennington/mARScom-modem/commits/sindri/dsp-research/)

## Next experiment

Recover the fixed 5471002 seven-bit pair, rival 280, omission 10. Match the original clock coordinates and the receiver's fractional positions. Apply the clock before the channel, linear interpolation after matched filtering and frequency correction after interpolation. Compare with and without the conjugate image at the frozen 552 weight. Check the shared-gain pair and difference errors against 0.317622 and 0.070969. Require a positive noisy guarded margin and intact, deletion and null controls before expanding the study. Retain factor 2 and all existing protections.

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
