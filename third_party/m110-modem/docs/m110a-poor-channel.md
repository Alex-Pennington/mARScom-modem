# m110a_rx on the Poor (two-path Rayleigh) rows: cost and bit errors

Issues mARScom-modem#22 (decode cost) and #21 (bit errors on the faded serial rows).

## Cost (#22)

After the end rule of #15, `m110a_rx` tests each power step by decoding the window to the audio
at hand (`signal_through`), and decodes each preamble chain of a message. On a faded 120 s 2400L
row (seed 1) there are 4 chains and the run took 265 s, 2.0 s per signal second; one decode of
the whole window costs about 0.35 s per signal second. The step tests of the front chain (windows
of 20, 80 and 130 s) took 87 s; each chain then decoded its first 30 s and the whole window.

Changes (`m110a_rx/main.cpp`): a chain behind the front chain takes the front chain's refuted
steps and its coverage verdict (`decide_end`'s `lead`) and its first-window verdict
(`decode`'s `lead`); a front chain that is settled (EOM, `success`, worst block 0.75 dB over its
threshold) is the only decode (`settled`), `--all-chains` restores the decode of each. On the
faded 120 s rows measured, stdout is byte-identical to 71aeeac (2400L 1 Hz sha 61a23cbaf066,
600L 2d4d23a9a4b8, 1200L def8a7e9ff12). The time fell only 10 percent (265 to 233 s on 1200L): no
faded row clears the gate today, so every chain is still decoded. The saving of `settled` shows
once #21 makes the faded rows decode (a message that clears the gate then costs one decode, about
0.35 s per signal second plus the step tests).

## Bit errors (#21): measurements, one variable at a time

Rows from `conformance/runner_lib.py` with the channel replaced; 30 s of data, channel seeds 100
to 102 (never 1 to 3), 2400L, `m110a_rx` at 71aeeac plus the #22 change.

| Experiment | Errors / 72,000 |
|---|---|
| 2400L Poor 2 ms 1 Hz 18 dB, seeds 100, 101, 102 | 19,831; 21,425; 36,984 |
| same, `--eq DFE_RLS` | 34,641; 26,594; 33,473 |
| same, `--eq MLSE_ADAPTIVE` | 39,316; 33,382; 38,832 |
| same, `--eq TURBO` (existing `apply_turbo_equalization_full`) | 37,249; 31,335; n/a |
| two paths 2 ms, static (no fading), 18 dB, seed 100 | 11 |
| two paths 2 ms, 1 Hz fading, 40 dB (no noise to speak of), seed 100 | 15,728 |
| one path, 1 Hz Rayleigh, 18 dB, seed 100 | 44,347 (EOM not found) |
| one path, 1 Hz Rayleigh, 40 dB, seeds 100, 101, 102 | 66,180; 196; 12,062 |
| one path, 0.2 Hz Rayleigh, 18 dB, seed 100 | 1,959 |

Reading:
1. The two-path structure is not the cause. A static two-path 2 ms channel (4.8 symbols of delay,
   inside the DFE's 11 feed-forward and 5 feedback taps) decodes with 11 errors in 72,000. The
   channel window and decision-feedback error propagation on two equal paths do not limit it.
2. Noise is not the cause. One Rayleigh path at 40 dB fails as badly as at 18 dB.
3. The cause is the equaliser following a fast-fading channel: one path with 1 Hz fading fails;
   0.2 Hz mostly does not. MIL-STD-188-110A 5.3.2 gives the known probe symbols every frame
   (2400L: 32 unknown, 16 known, a probe every 20 ms), so the channel gain is observed about 10
   times per fade period. The LMS DFE (`FrameDfe`: 11 + 5 taps, step x4 tracking) adapts from the
   probes and its own free 8-PSK decisions (2400 and 4800 have no reduced constellation), and
   loses the channel in a deep fade. No other equaliser option in `ModemRX` fixes it (the five
   rows above), so they share the same limit (TURBO.md: the channel estimate between probes and
   the decisions at round 0).
4. Seed 100 reads a carrier offset of +5.6 Hz (acc 24.7 percent) on a flat channel whose offset
   is 0: a fade in the preamble biases the offset estimate. Seeds 101 and 102 read -0.8 and
   0.0 Hz. Untested whether it alone explains the seed 100 failure.

## What is left (not done)

The App C fix, in this order: a probe-driven channel estimate (the probes every frame, spline or
linear interpolation of the taps between them, as TURBO.md's genie table) with a linear MMSE
equaliser, genie-tested first (true symbols fed back, true channel) on the one-path rows above;
then soft decision feedback from a K=7 rate-1/2 BCJR (the 110A code) and a re-estimation loop, kept
selectable beside the existing path. `third_party/m110-modem` has no dependency on
`third_party/m110b-appc`; the turbo pieces would be ported into `src/equalizer/` (self-contained)
rather than linked. The one-path 1 Hz rows above are the quick test bed: no multipath, no 5 ms
window, and the cause is isolated.
