# Probe-guided MMSE feedback (#72)

Experimental API option, disabled by default. Integration parent b9ffb652bd8b4da0e5d90db304fcd5d8874667a1 (integration/full-110-61) includes the 4800S, low-rate and block-windowed changes from #43, #45 and #53, plus the live 4800 and low-rate follow-up 0ad8f4f. Rebuild API clients because RxConfig has a new field.

```cpp
m110a::api::RxConfig cfg;
cfg.equalizer = m110a::api::Equalizer::MMSE;
cfg.mmse_feedback.policy = m110a::FeedbackPolicy::ProbeGuided;
```

Stock leaves the existing prior alone. ProbeOnly resets unknown symbol means to zero and variances to one after each update. ProbeGuided sums squared prediction error over known probe locations and divides by received energy there. The prediction uses the current channel fit and the means which entered the fit. This is an in-sample confidence proxy. It includes interference from uncertain neighbours and does not estimate unbiased noise power.

Keep full confidence through a ratio of 0.25, then ramp down linearly to zero at 0.75. No labelled probes leaves stock feedback intact. For repeated coded bits (150L, 300L), clamp the multiplier to at least 0.98. Development seed 101 exposed quality rejections despite correct bytes at both rates with the unrestricted rule. Apply the multiplier to unknown symbol means and restore unit-energy variance as 1 − |mean|². Never attenuate known probes. Counters count frame updates including the last iteration, not unique frames or changed payloads. Allocate a distinct optional stats object per receiver. No change to automatic acquisition, window sizes, lookahead, iterations, quality gates, fallback logic or transmitted symbols.

## Offline reproduction

From the repository root on native Linux with g++, static C++17 runtime and Python 3.12+ standard library:

```sh
export OUT=$(mktemp -d)
bash experiments/hf-phase3/build.sh
mkdir "$OUT/replay"
"$OUT/trial" 150L fade 101 "$OUT/replay"
python3 -I experiments/hf-phase3/verify.py 150L fade 101 "$OUT/replay" 0
```

The build runs unit tests, a native clean 2400L replay and negative verifier tests. The trial is single-threaded. It generates one 48 kHz ModemTX burst, adds one second of lead and three of tail, applies the existing Appendix E simulator once, and replays the same in-memory samples with fresh AUTO receivers. File uses the whole-buffer decode API. Stream feeds 480-sample chunks, drains block records and calls finish. No LAN, radio or device. Firmware and default CLI modes stay unchanged. The comparison is against stock MMSE including its existing fallback. A zero frame count identifies cases where the feedback loop did not run.

TSV header fields are mode, profile, seed, sample count and a 64-bit FNV-1a fingerprint of float sample bytes for cross-host diagnostics. Rows are path, policy, detected mode, accepted flag, EOM flag, block count, first non-empty block input sample (-1 when absent), worst simulated queue backlog in microseconds, wall and CPU microseconds, process high-water RSS in KiB, frame updates, reduced updates and hex payload. The stream acceptance proxy requires every block to pass and the final verdict to succeed. The whole-buffer path uses its final verdict. Backlog models an unpaced replay with 10 ms between arrivals, and includes final flush cost. This is a scheduling proxy rather than a physical endpoint measurement. Peak RSS is cumulative across the task.

Compare file and stream separately. The scorer derives the payload independently from the seed. Only received samples reach ModemRX. Missing bytes count as eight bit errors, extra bytes disqualify exactness. Inspect mode, EOM and acceptance separately. Preserve negative findings even if a candidate loses. The Phase 3 cluster packet freezes the parameters and uses new seeds.
