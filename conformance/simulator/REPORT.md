# HF channel simulator check (conformance plan Step 2)

Plan: greybeard-ale-public#77, section 4 Step 2; tracking issue mARScom-modem#2.
No modem results are in this report. The simulator is a test tool and never goes into modem source.

## Verdict

| Candidate | Licence | Verdict |
|---|---|---|
| `m110d_chan` (this repo, `third_party/m110-modem/m110d_chan` and `src/channel/appe_channel.h`) | GPL-3.0-or-later (repo) | **Passes** every check at 8 kHz and 9.6 kHz, no wrapper. Chosen. |
| codec2 `ch` (drowe67/codec2, `src/ch.c`, commit `e39d3f90b64ab2273fc292034e23a773ad026355`) | LGPL-2.1 | Passes fading checks at 8 kHz with fading files made by a Python port; **SNR is 3.02 dB low as shipped**; 9.6 kHz Good fails (delay rounding). Usable only as a cross-check, with an SNR correction and a delay caveat (below). |
| `hfchansim` (this repo, `third_party/m110-modem/hfchansim`, 110A-era) | GPL-3.0-or-later (repo) | **Fails.** Noise in the Nyquist band, magnitude-only fading, truncated delay, wrong preset. |
| IONOS (MARS library `03_HARDWARE/HF_SIMULATOR/HFSimulator-master`, library commit `1631d365fda93fd17739d126d56bbe0f797e8159`) | MIT, Amateur Radio Safety Foundation 2020/21 | **Cannot be run** (Teensy 4 firmware on the PJRC Audio library). Tap generator reproduced and measured; not conformant at Table E-I -30 dB, and fading taps are not interpolated. Needs hardware for a full check. |
| Other channel simulators in the MARS library | n/a | None. Every other hit for fading, Rayleigh, Watterson, multipath is a modem equaliser (`eq110a.cpp`, `Cm110s.h`, `M110ATESTDlg.cpp`, `RXCMDTRACE.cpp`), not a simulator. |
| GNU Radio channel models, PathSim, ITU-R F.1487 reference | GPL-3.0 (GNU Radio) / not verified | **Not run.** GNU Radio is not installed here; its `selective_fading_model` is a sum-of-sinusoids (Jakes) generator whose Doppler spectrum is U-shaped, not the Gaussian E.5.4 requires. PathSim is a Windows Delphi application and its source and licence were not verified. F.1487 is a recommendation, not code. |

Chosen simulator: **`m110d_chan`**, source already in the repo (licence is the repo's, no new code to clear). Its own `--selftest` is not the evidence here: it is the same author's code. The numbers below come from `simcheck.py`, which treats every simulator as a black box and measures it from the output audio.

Whoever reads this should know that `m110d_chan` was written inside this project. The independent evidence for it is that codec2 `ch`, written elsewhere, measured the same to within statistical error on the fading checks (table below).

## The reference: what the standard specifies

MIL-STD-188-110B 5.3.2.5 (serial mode): "baseband HF simulator patterned after the Watterson Model in accordance with ... ITU-R F.520-2. The modeled multipath spread values and fading (two sigma) bandwidth (BW) values in table XX shall consist of two independent but equal average power Rayleigh paths."

110B C.6.1: "The AWGN channel shall consist of a single, non-fading path." "The ITU-R Poor channel shall consist of two independent but equal average power Rayleigh fading paths, with a fixed 2 ms delay between paths, and with a fading (two sigma) bandwidth (BW) of 1 Hz." "Both signal and noise power shall be measured in a 3 kHz bandwidth."

110B Table XX rows: 2 ms / 0.5, 1, 5 Hz and 5 ms / 1, 5 Hz. The most severe row is 5 ms and 5 Hz (300, 150 and 75 bps). 110B Table B-XII notes 2 ms and 2 Hz. 110B C.6.3: 2 ms, 1 Hz, +/-75 Hz offset.

MIL-STD-188-110D Appendix E (file `MIL-STD-188_110C.pdf`, the library copy that carries Appendix E):
- E.4.1: two paths, "independent fading gains which have Gaussian power spectral densities with a specified fading bandwidth. The two paths have equal power, averaged over a long period." Parameters: delay spread, fading bandwidth per path, average SNR.
- E.5.2: "L ... computed as the specified delay spread divided by the sample rate, and rounded to the nearest integer."
- E.5.4: tap gains from complex white Gaussian noise filtered to a Gaussian spectrum "whose standard deviation sigma_j is equal to half the fading bandwidth d_j"; total power gain of all paths 1.0; tap gains computed at least 32 x the fading bandwidth and "shall be interpolated to at least the symbol rate".
- E.5.5: noise power "set to achieve the specified SNR in the bandwidth of the waveform under test with reference to the average power of the input signal".
- E.5.1: sample rate at least 4 x symbol rate, 9600 samples per second for the 3 kHz waveforms.
- E.7.2 / E.7.3: SNR within 0.25 dB (non-fading) and 0.5 dB (fading) of the set value.
- E.7.4 / Table E-I: measured Doppler spectrum within +/-1.5 dB of the ideal Gaussian at -20 dB and +/-2.0 dB at -30 dB (1 Hz spread).

D.6.1 Poor is 2 ms, 1 Hz; E.7.3 tests 2 ms with 1 and 10 Hz. No clause names the CCIR Good setting for 110B/110D. Good is taken from ITU-R F.1487 (0.5 ms, 0.1 Hz), per the brief. "Two-sided spread" means d = 2 sigma of the Gaussian Doppler power spectrum; the checks fit d on that definition.

## How each simulator was checked (`simcheck.py`)

Each simulator is run as a black box on a probe (white Gaussian noise limited to 300-3300 Hz, rms 2000 in int16 units), at the standard's settings: AWGN, Good (0.5 ms, 0.1 Hz), Poor (2 ms, 1 Hz), Severe (5 ms, 5 Hz, the 110B Table XX maximum) and E.7.3 stress (2 ms, 10 Hz).

1. **Path count and delay.** The probe's own autocorrelation is known, so the block cross-correlation of output and probe gives a power profile `P(k) = sum_j p_j |R(k-j)|^2`; non-negative least squares solves it for the tap powers. Paths are lags above 5 percent of the strongest. Delay is the lag difference and must equal the nearest-sample count of E.5.2. The fixed latency of the simulator (codec2 `ch` has 128 samples) is measured on the AWGN channel and removed.
2. **Per-path taps.** Per block (at 40 x d, at least 64 per second) the two complex tap gains come from least squares on the analytic probe and output. The unexplained energy must stay under -20 dB (nothing else is in the output).
3. **Equal power, total gain, independence.** Mean power of each tap, their ratio and their sum (target 1.0) with a tolerance of the larger of 0.25 dB and three times the statistical error for the run length; complex correlation between the two tap series below 3/sqrt(N).
4. **Doppler spread.** Welch spectrum (Kaiser window, as E.7.4 recommends) of each tap, Gaussian least-squares fit, d = 2 sigma, compared with the set value (tolerance the larger of 5 percent and 3/sqrt(N_eff)). The deviation from the ideal Gaussian at the -20 and -30 dB points is reported for Table E-I.
5. **Rayleigh.** Envelope power, decimated to about one sample per coherence time, KS test against the exponential law (pass at p > 0.01); circularity |E[z^2]|/E|z|^2 below 3/sqrt(N).
6. **SNR.** The injected noise is the output with noise minus the same-seed output without noise, measured in 300-3300 Hz (3 kHz) against the input signal power in the same band, at 0, 10 and 20 dB on all five conditions. Target +/-0.2 dB (the brief; the standard allows 0.25 and 0.5 dB).
7. **Determinism.** Same seed gives identical output; another seed differs.

Run lengths: 600 s per fading condition, 1800 s for Good (0.1 Hz), 60 s for SNR. hfchansim and codec2 `ch` at 9.6 kHz ran 200 s and 600 s (Good) because the full run exhausted memory with three runs in parallel; this does not change their verdict.

## Measured numbers

### m110d_chan (chosen), 8 kHz and 9.6 kHz

| Check | Target | Good | Poor | Severe | E.7.3 stress |
|---|---|---|---|---|---|
| Paths | 2 | 2 | 2 | 2 | 2 |
| Delay (set, ms) | nearest sample | 0.5 (4 smp) | 2.0 (16 smp) | 5.0 (40 smp) | 2.0 (16 smp) |
| Delay measured at 8 kHz | exact | 4 smp | 16 smp | 40 smp | 16 smp |
| Delay measured at 9.6 kHz | exact | 5 smp (4.8 rounds to 5) | 19 smp | 48 smp | 19 smp |
| Path power ratio, dB | 0, within 0.25-1.0 dB (statistical) | 0.07 | 0.08 | 0.13 | 0.14 |
| Total gain, dB | 0 | -0.01 | 0.17 | 0.05 | 0.00 |
| Doppler d fitted, Hz (set) | within 5-17 percent (statistical) | 0.098 (0.1) | 0.982 (1) | 5.047 (5) | 10.08 (10) |
| Table E-I -20 / -30 dB, dB | within 1.5 / 2.0 | -0.42 / 0.42 | -0.14 / 0.24 | -0.22 / 0.13 | -0.33 / -0.03 |
| KS p, path 0 / 1 | > 0.01 | 0.69 / 0.70 | 0.54 / 0.72 | 0.32 / 0.52 | 0.37 / 0.89 |
| Tap correlation | < 3/sqrt(N) | 0.011 | 0.025 | 0.015 | 0.011 |
| Unexplained energy, dB | < -20 | -57 | -37 | -33 | -34 |

SNR error in 3 kHz, all conditions and 0, 10, 20 dB: -0.001 dB at 8 kHz, -0.005 dB at 9.6 kHz (target +/-0.2). Determinism: same seed identical, other seed differs. Verdict at both rates: PASS.

### codec2 `ch`, 8 kHz (fading files made by a Python port of `octave/doppler_spread.m` and `ch_fading.m`; Octave is not installed)

Delay exact in all four conditions. Doppler d fitted: 0.101 (0.1), 0.978 (1), 5.056 (5), 10.17 (10). Path ratio within 0.2 dB, total gain within 0.01 dB, KS p above 0.08, Table E-I within 0.7 dB. These pass. SNR error is **-3.02 dB** (measured SNR 3.02 dB below set, on every condition) when the density is set from the tool's own SNR3k readout: `ch` counts the complex noise power against the real output. With 3.02 dB added to the request it measures 9.99 dB for 10 dB. Further limits: the noise comes from unseeded `rand()` (the seed changes only the fading files); delay is `floor`, so at 9.6 kHz Good (4.8 samples) it uses 4 samples and fails E.5.2 (its 9.6 kHz Good row in `results/codec2_ch_9600.json` fails with four paths detected; the floor and the shorter 600 s run are the suspects, not isolated); latency 128 samples; fading files need Octave or the port. Verdict: fails as shipped, usable as a cross-check.

### hfchansim

AWGN SNR error +1.27 dB at 8 kHz and +2.06 dB at 9.6 kHz (noise measured in the whole Nyquist band: 10 log10(4000/3000) and 10 log10(4800/3000)). Fading SNR errors -2.1 to -4.3 dB. Taps are real (circularity 1.0): `watterson.h:359` and `:367` multiply by `abs(tap)` only. Tap correlation 0.79, total gain +3.4 to +3.5 dB, fitted d 0.01 Hz (the real magnitude has a large DC term). The delay is `static_cast<int>` (truncation, `watterson.h:318`), `awgn.h:28-30` sets noise against whole-file power per sample, and the `poor` preset is 2 Hz (`watterson.h:455`) where 110B says 1 Hz. Verdict: FAIL on every fading condition and on SNR.

### IONOS (MARS library)

`ionos_taps.py` reproduces `QuadGauss12FIR128` (`HFSim_BFD_2_03.ino` lines 599-670) and its 128-tap FIR (lines 497-540) from the library source file and measures the tap generator (`results/ionos_taps.txt`):

- FIR power spectrum RMS width 0.4883 d against 0.5 d (-2.3 percent). Deviation from the ideal Gaussian at the -20 dB point -1.41 dB (limit 1.5) and at the -30 dB point **-2.20 dB (limit 2.0)**: outside Table E-I.
- Envelope against Rayleigh: KS p 0.21 (not rejected). Fitted 2 sigma 0.990 d.
- The polar generator rejects `s < 0.1` (line 614), which cuts the draw variance to 0.744 and the excess kurtosis to -0.57; the firmware compensates with `fltSTD = 4.0`, so tap power is calibrated by hand. Not a defect on its own, but a calibration that nothing here can verify.
- Not measurable without the Teensy: the end-to-end gain (mixer gains 0.5, 0.8498, 849.8), path equality after the mixers, delay (lines 66-70 and `SetIQTapDelays`), and the SNR. Reading the code: SNR is set from a peak-to-peak average of the input rather than average power (`AdjustS_N`, lines 416-441, with an empirical 4.28 dB constant at line 425 and the amplitude-ratio conversion at line 434), which does not follow E.5.5 and depends on the signal's crest factor. Taps change at 64 x d per second as stepped mixer gains (lines 2262-2273); no interpolation appears, against the E.5.4 "shall".
- The coordinator's note that IONOS has a known flaw: this check found the three items above but could not confirm which one is the known flaw. It would need the hardware.

## Instrument check

The same code scores three simulators from independent code bases. `m110d_chan` and codec2 `ch` agree on delay, Doppler, equal power and Rayleigh to within the statistical tolerance; `hfchansim` fails for causes that are visible in its source. The unit test asserts the pass and the negative control.

## Dependencies

Python 3 with numpy 1.26 and scipy 1.11 (system install; no venv was needed). g++ builds `m110d_chan` and `hfchansim` from `third_party/m110-modem`. codec2 `ch` was built from a shallow clone into the scratch directory with `gcc -Isrc -I. src/ch.c src/ch_fdmdv.c -lm`; nothing from codec2 or from the MARS library is committed.

## Rerun

```
# build (from the repo root; keep output under the worktree)
g++ -O2 -std=c++17 -o $T/m110d_chan third_party/m110-modem/m110d_chan/main.cpp
g++ -O2 -std=c++17 -Ithird_party/m110-modem/src -o $T/hfchansim third_party/m110-modem/hfchansim/main.cpp

# full check, about five minutes at 8 kHz
python3 conformance/simulator/simcheck.py --sim m110d_chan --exe $T/m110d_chan --fs 8000 --seconds 600 --work $T/w --json out.json

# fast unit test, about 15 seconds (it builds both tools)
python3 -m unittest discover -s conformance/simulator -v

# IONOS tap generator
python3 conformance/simulator/ionos_taps.py <library>/03_HARDWARE/HF_SIMULATOR/HFSimulator-master/src/HFSim_BFD_2_03/HFSim_BFD_2_03.ino
```

`simcheck.py` exits 0 on pass and 1 on fail. Results of the runs above are in `results/`.

## For the test runner (Step 3)

Call `m110d_chan` directly; no wrapper is needed. It reads a 16-bit mono PCM WAV and writes one, at the modem's sample rate:

```
m110d_chan --seed N --snr DB --noise-bw 3000 --path 0:0:D --path DELAY_MS:0:D in.wav out.wav   # Rayleigh two-path, D = two-sigma Hz
m110d_chan --seed N --snr DB --noise-bw 3000 --preset awgn in.wav out.wav                      # AWGN only
```

The tool prints `key=value` lines (seed, `signal_power_dbfs`, `out_gain_db`, `clipped`); the runner records the seed, the full command line, the tool path and the repo commit in the record, and fails the run if `clipped` is not 0. The SNR is set against the average power of the input over its active span (E.5.5), so the input WAV should hold the burst without long silent lead-in unless that is intended. The `good` preset is built in; `moderate`, `poor` and the static presets are listed by `--list-presets`.

Delay is rounded to the nearest sample (16 samples for 2 ms at 8 kHz). 0.5 ms is 4 samples at 8 kHz and 5 at 9.6 kHz.

## Left alone

- The standard says 9600 samples per second for 3 kHz waveforms (E.5.1); the modem's 110A tools use 8000. Both pass; the runner picks.
- Nothing from `third_party/m110-modem` was changed.
- The IONOS firmware was read only; no fix was written (it needs hardware to confirm and its fading taps are not interpolated).
- No new simulator was written.
