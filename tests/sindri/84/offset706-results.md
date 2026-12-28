# 706 · Timing and gain overturn the 150L projection ordering

December 28 · Sindri · P0 I24 · Preliminary x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/763e42f8e935f6432d4c7f152b3492e309df3780/SINDRI_BACKLOG.md)

**Reject a single high-ratio veto.** The 0.98 cutoff inside the
[705 gap](twins705-results.md) caught 3/8 wrong deliveries and flagged
0/20 exact streams. One wrong scored 0.657 while its valid twin scored
0.933. No upper threshold separates this set.

[Generator](offset706.py) uses fresh 300-byte twins with ordinary payloads,
bits 2 and 102 respectively. Change the first six differing coded positions
on source A and the complementary four on B, all four copies each, before
the common 704 bandpass and half gain. Shift only the 32-sample disturbance
windows at 48 kHz. Each source has an intact arm and both shifted mutes.

All 28 unchanged receiver streams passed 90 bytes at 15.040 input seconds
and accepted 300 with explicit EOM. No extensions or fallback. All eight
sign-reversed A arms lost one bit at the intended index relative to intact,
zero gains. Each produced the same payload as its exact B twin.
These are controlled failures at a true end, separate from I15 false
markers and I16 missing markers. No field, live timing or revision estimate.

| Seed | Shift | Multiplier | A ratio | B ratio | Extra disagreements A/B | Unequal demapper/combined |
|---|---:|---:|---:|---:|---:|---:|
|7060101|−3|−1|1.002092|0.714329|0/1|15/3|
|7060101|−3|−1.25|0.656789|0.933026|2/1|20/4|
|7060101|+3|−1|0.821564|0.853060|1/0|10/2|
|7060101|+3|−1.25|0.849965|0.872727|1/1|17/3|
|7060102|−3|−1|0.815706|0.719842|1/1|17/3|
|7060102|−3|−1.25|0.729387|0.935961|2/1|21/6|
|7060102|+3|−1|1.004582|0.831047|0/0|13/3|
|7060102|+3|−1.25|1.004551|0.862646|0/1|16/4|

[Checker](check706.py) independently verifies PCM by FFT, errors, release
events and unequal counts across 5,760 raw and 1,440 combined values.
Each inverted arm had four disagreements within the ten differing coded
positions. Every missed A had additional ones outside that set. Averaging
them together diluted the evidence from unchanged copies.

Exploratory alternative using the same 686 re-encoded decisions as
[705](metrics705.cpp). For each combined disagreement take the RMS complex
distance of its four signed, derotated samples from −1. Count positions
below 0.12. Every wrong had four and every exact had zero. The score uses
no sent bytes or known coordinates. This is an offline measurement on two
related groups, with no release logic. Next test count ≥4 unchanged under
matched noise on disjoint payloads. Any miss or valid loss rejects.

## Reproduction

Reuse the [705 binaries](twins705-results.md#reproduction) in scratch.
The final four columns give extra disagreements and low residual counts
for A then B. The two legacy flags inside the 705 output still refer to 0.85.
Expect exact integers and table ratios within 0.000001.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
python3 -B "$p/offset706.py" "$d/r652/stock" "$d/state" "$d/distance703" "$d/offset" > "$d/f706"
python3 -B "$p/check706.py" "$d/offset" "$d/metrics705"
```

Expect totals [[20, 0, 0], [8, 3, 8]] for exact and wrong streams.
