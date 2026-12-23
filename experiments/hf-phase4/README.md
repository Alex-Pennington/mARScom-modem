# Phase 4 • Guarded 4800S file retry (#72)

[Phase 3 findings](https://github.com/Alex-Pennington/mARScom-modem/issues/72#issuecomment-7993221793) motivate keeping stock as default. Build clients and the library together. FeedbackStats has grown.

```cpp
m110a::api::RxConfig cfg;
cfg.equalizer = m110a::api::Equalizer::MMSE;
cfg.mmse_feedback.policy = m110a::FeedbackPolicy::Guarded4800;
```

Only whole-buffer MMSE with a detected 4800S record can retry. Use the weakest block's margin over the existing threshold in [0, 14) dB as a proxy for marginal reception. The initial 6 dB window missed all five development fades and stress cases. A 14 dB window places the upper bound at 26.5 dB, between the weakest block of seed 101 fade (26.07) and AWGN (26.81). This exploratory window can include noisy signals without fading. Require successful stock decoding, nonempty bytes and the actual EOM sequence. Retry once in an isolated receiver with Phase 3 probe guidance (prior weight decreases linearly from 1 to 0 between residual ratios 0.25 and 0.75). Select it only after actual attenuation, success, the same mode, sequence EOM, equal payload length, at least 0.1 dB higher minimum block quality and no decline in overall quality. Otherwise return stock. A quality improvement cannot certify payload integrity. Count every new false delivery as a failure of the promotion gate.

Streaming including whole-buffer fallback and all other modes keep stock decisions. The trial also measures unrestricted Phase 3 guidance for comparison. No simulator labels reach the receiver. No added lookahead, but the extra file pass costs time. Stats accumulate frame updates across both attempts. Use a separate stats object per receiver. The replay build serialises both 75 bps retry paths, including AUTO fallback. Normal builds retain existing parallelism.

## Offline checks

Use native Linux, static g++ C++17 and Python 3.12, from the source root.

```sh
export OUT=$(mktemp -d)
bash experiments/hf-phase4/build.sh
mkdir "$OUT/replay"
"$OUT/trial" 4800S fade 101 "$OUT/replay"
python3 -I experiments/hf-phase4/verify.py 4800S fade 101 "$OUT/replay" 0
```

The build runs policy unit tests, clean 2400L smoke, fallback equality and corruption checks. Reserve seeds 100–199 for development. Use fresh held-out seeds for cluster validation. No RF or network.

See [Phase 3](../hf-phase3/) for capture, reference scoring and original fields. The six rows now cover stock, guided and guarded per file and stream in rotated order. Before the private hex payload, after reduced updates, the TSV adds retry count, selected count, maximum push including drain (µs), pushes over 10 ms and finish including drain (µs). The first-block sample index measures input needed, independent of wall time. Backlog is an unpaced simulation. Peak RSS covers the process. Keep all records private and publish aggregates only.
