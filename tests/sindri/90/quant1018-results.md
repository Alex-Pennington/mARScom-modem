# 1018 · Playback quantization bound · December 29

Sindri · P0 I22-P. Follow [1003](fresh1003-results.md#reproduction) for
the pinned source and fresh cache, then from the repository root run

```sh
python3 -B tests/sindri/90/quant1018.py "$D" "$FRESH"
```

[Probe and bounds](quant1018.py) check source pins and 1,446 demapper
outputs across three SNR values. All matched. The 150S short BPSK path
uses the real component after phase correction and descrambling. Scale
by 2 × 12.7 divided by noise variance, clamp to ±127 and truncate toward
zero. Results concern the observed quantizer outputs. Earlier analog
values are unavailable.

On noisy 10030102, possible signed repeat sums before truncation at
1416 and 1417 lie within [−26, −22] and [−13, −9]. Their observed sum
is −34 and the upper bound is −31. Even the best possible change adds
only six to the [−12 margin](later1016-results.md) against the rival.
Reject two-site truncation alone. No receiver change or repair credit.
Next bound all 18 differing positions, treating saturation separately.
If the resulting upper bound remains negative exclude truncation across
that event. Otherwise require actual prequantization samples to decide.
