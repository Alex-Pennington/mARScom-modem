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

## The fix (#21): probe-fitted channel, MMSE equaliser, BCJR turbo loop

`src/equalizer/mmse_turbo.h`, selected with `--eq MMSE` and the default of `m110a_rx` for the coded
long-interleaver modes (2400L, 1200L, 600L); the other modes and `--eq DFE` take the LMS DFE as
before. It is the approach that fixed 110B Appendix C on the Poor channel (#16), written again here
because `m110a_rx` does not depend on `m110b-appc`. It works on the whole record of data and probe
symbols and runs four passes of:

1. a channel fit per frame: weighted least squares over a triangular window of 9 frames (a tap and
   its slope per frame) from the known probes (5.3.2) and the soft symbols (mean and variance) the
   decoder has so far, with a prior on each tap from the long-term power profile (the profile and
   the noise variance are refined by three fits before the first pass);
2. the MMSE filter of each symbol, which cancels the soft estimates of the other symbols
   (Tuchler, Singer and Koetter 2002) and gives bit LLRs from the filter's output and its gain;
3. the deinterleave per block, the BCJR of the K=7 rate-1/2 code (Table C-III polynomials, the
   trellis of `ConvEncoder`) and the interleave of its extrinsic LLRs, which become the soft
   symbols of the next pass.

The last pass's LLRs go to the ordinary `decode_soft_bits` (deinterleave, Viterbi).

What the diagnosis above missed, found with the genie test (true symbols fed to the fit, then to
the feedback):

- The receiver's symbol timing hops between the two paths (the `grid step` lines of the verbose
  output: plus and minus 4.75 symbols for a 2 ms path), so the strong path sits 5 symbols before
  the cursor for seconds at a time. A fit with taps only after the cursor leaves that energy
  unexplained (residual 0.055 against 0.003 noise at 18 dB) and no equaliser can recover it. The
  fit now spans the taps with power: a wide fit of the first 20 s (14 before, 16 after the
  cursor) sets the span, two symbols of margin beyond the taps above 0.3 percent of the power
  (15 taps for 2 ms, 29 for 5 ms).
- With the span right and the true symbols fed back the fit decodes with no errors; the fit from
  the probes alone, without the prior on the taps, stalls (5,500 errors in 72,000) and with a
  poor noise estimate collapses (11,000). The prior and a starting noise level of 2 percent of
  the received power fix both; the turbo passes then take the fit to the noise floor (0.004 against
  0.003 for the genie).
- The carrier offset: the fit removes the mean rotation of the taps from frame to frame two
  apart before it starts (under 2 Hz on every record here). The +5.6 Hz read of seed 100 in the
  table above did not recur on the 30 s records of this branch (the front end reads -0.2 Hz on
  seeds 100 to 102), so the bias of a fade in the preamble was not tested against the new path;
  the fit would absorb a rotation of a few Hz in any case.

Result on 30 s records, channel seeds 100 to 102 (never 1 to 3), through `m110a_rx`:
2400L 2 ms 1 Hz 18 dB 0, 0, 0 errors in 72,000 (DFE 19,831; 21,425; 36,984); 2400L 5 ms 1 Hz 30 dB,
2400L 2 ms 5 Hz 30 dB, 1200L 2 ms 1 Hz 11 dB and 600L 2 ms 1 Hz 7 dB, 0 errors each. 2400L at 16
and 14 dB (seed 100): 0 errors. Cost on those records: the equaliser takes 0.2 s per signal second
at 15 taps and 0.5 s at 29 taps (the front end takes 0.4).

## What is left

- The quality gate (`quality_threshold_db`, `block_quality_threshold_db`) is the DFE's: it reads
  the SNR of the equalised probes. On the 600L row (7 dB) the worst block of a 600 s message reads
  below the 3.0 dB block threshold with no bit error, so `success` is 0 and #22's settled front
  chain does not apply (every chain is decoded, 1660 s for 600 s of signal). A gate that reads the
  equaliser's own per-frame post-equalisation SNR (the gain of its filter) into `block_quality`
  would be the next step; it must be checked against wrong decodes (low SNR AWGN, false preambles)
  before the thresholds are trusted.
- #22: with 2400L and 1200L clearing the gate, the settled front chain decodes once, but a decode
  costs 0.55 s per signal second (front end 0.35, this equaliser 0.2) and the step tests decode
  windows of 20, 80 and 130 s and more first. 0.25 s per signal second needs a cheaper front end
  and fewer step decodes, not a faster equaliser. An early stop of the passes and no re-equalising
  of settled symbols after the second pass cut the equaliser by a quarter on the records above
  (same errors); not applied.
- The short-interleaver modes (2400S, 1200S, 600S) and 4800 keep the DFE: the zero-interleave
  detection reads the demapper's soft bits.
- The 110A known-bad pre-check (10 dB under the row's SNR) no longer fails on 2400L 2 ms 5 Hz and
  2400L 5 ms 1 Hz (and their 110B and 110D twins): they decode with no error at 20 dB. At 20 dB
  under the row's SNR they fail (3,041 errors for the 5 Hz row, 3 for the 5 ms row, which allows none in 40 s).
