# 589 — selected B soft-disagreement spatial attribution

**Decision:** retain all C85 quality, raw, A/B agreement, prefix and admission protections; reject the prior-only probe-support explanation for soft-gate rejection. No receiver or delivery changes. The rejected exact replays each have concentrated physical-frame disagreement, but not at the frames where the frozen independent known-probe prediction is low. Do not discard these disagreement observations or raise the soft limit.

## Frozen hypothesis and validation

Follow [586](quality586-results.md). Native B soft disagreement is the sum of absolute LLR mass on physical coded bits disagreeing with the selected decoded word's re-encoding, divided by total nonzero LLR mass. Instrument after B decode only. Independently re-encode and interleave the actual B result into original physical order, compute each frame numerator/denominator/hard-count, assert totals equal native B within 1e-12, no use of synthetic truth in instrumentation. Includes the native per-symbol noise variance (or frame sigma2 fallback) and erasure handling. This is not a candidate ranking or altered LLR.

Hypothesis frozen: at least 75% of each selected soft-only exact extension's disagreement mass comes from frames whose earlier known pilot channel forecast is below 0.40 (existing 560 support floor). Fit preceding expected probe only, freeze estimated taps/base, forecast current known pilot, report fixed gain support/coherence; prior fit must be >=.40, otherwise unknown, as for unavailable previous pilots. This is independent of decoded data bits, not independent mode truth or a data-channel error bound. Compare B0 vs B1 and genuine short twins, one exact clean but independently disagreeing 582 replay, plus four new disjoint twin groups (8 fresh waveform cases). No threshold sweep. All targeted six output rows match 586 outside CPU; all 8 fresh paired rows match with instrument off/on outside CPU. 23 B block observations across these traces (correlated, some same input replay; not 23 independent cases).

## Results

| Exact extended replay (B block 1, zero-index) | Soft | Hard disagreements | Physical frames contributing | Frame shares | Mass on low independently supported frames |
|---|---:|---:|---|---|---:|
| 5840301 | .0001753124 | 43 | 8, 9 (1-index within block) | 72.10%, 27.90% | 0% |
| 5860101 | .0004018583 | 73 | 3, 4 | 82.83%, 17.17% | 17.17% |
| 5821101 | 0 | 0 | none | n/a | n/a |

Native limit .00015. 5840301 held fixed-gain forecast at contributing frames .663/.659, earlier fit .954/.754, B frame sigma2 .063/.048. 5860101 contributing held .440/.261, earlier fit .821/.462, B sigma2 .065/.036. Unknown prior frames contribute zero disagreement in both exact soft-rejected targets; 5860101 has five such frames, 5840301 none. 5821101 clean exact B1 has two low-support frames and no disagreement; independent full A/B agreement still fails (586). The early wrong B marker can have zero native disagreement (586). True-short 5840301's exact-but-unclean native B block has all 156 hard disagreements and all bad mass concentrated on one frame whose forecast passes the floor; no reason to waive soft. Hypothesis falsified on **both** exact extensions: neither satisfies 75%; no target candidate. Earlier probe support is not a calibrated data-quality guard.

Four fresh disjoint groups 5890001/5890101/5890201/5890301 frozen 36/30 dB Poor/AWGN, mixed/same/decoy/null. Receiver (both arms): 2/8 first exact clean, 0/8 wrong clean first, 3/8 second exact. Fresh nonclean B soft-failed block observations have low-support bad-mass shares 86.68%, 15.49%, 0%, 27.55%; not a reliable discriminator (one includes 84.51% unknown support). No new wrong, loss or added report due to the instrument.

Next C85: inspect the existing B equalizer `design_dfe` per-segment success and fallback accounting: native failures can leave first-pass samples, initialize per-symbol s2 to 1, and omit a failed segment from s2sum while dividing by all data symbols. Instrument actual per-segment success/fallback, predicted variance and held known-probe residuals at these soft-contributing frame regions and genuine-short control, before any proposed correction; require block soft recomputation and original receiver identity, follow with disjoint controls. This is a source-level question, not a demonstrated bug in these cases. If no segment fallback or no transferred independent calibration, do not change quality; move to a ranked independent mechanism. Preserve all 49 primary probe, 25 direct, 21 stock exact identities and all integrity protections; no full suite or local large panel here.

## Reproduction

On the public research commit containing this file, Python 3.12+, GCC 14.2.0 C++17 -O3, Linux x86-64; the helper derives all data from public deterministic seeds and copies sources to an output dir. The three targeted pairs can optionally be checked against a prior 586 audit directory, fresh on/off identities assert in summarize.

```sh
python3 -B tests/sindri/85/spatial589.py --root . --out /tmp/spatial589 --phase run
python3 -B tests/sindri/85/spatial589.py --root . --out /tmp/spatial589 --phase summarize
```

All B physical frame hard/soft totals match native. No raw logs, copied code, binaries or private material committed. No frozen full 49-primary, independent transmitter, ARM64, live/interoperability, or receiver-cost qualification; no verified breakthrough. W0 next alternate P0 I01 measured-delay path/finger support (587–588).
