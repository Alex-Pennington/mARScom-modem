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
long-interleaver modes (2400L, 1200L, 600L; since then 300L and 150L, and the short-interleaver
modes from 150S to 2400S: "Short interleaver under the MMSE equaliser" below); the other modes and
`--eq DFE` take the LMS DFE as before. It is the approach that fixed 110B Appendix C on the Poor channel (#16), written again here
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

## Quality gate of the MMSE equaliser (#21)

`--eq MMSE` reads the gate from the equaliser itself. Its filter's gain `mu` of the last pass gives
each data symbol an output noise `(1 - mu) / mu` (signal power 1); the mean over a frame's data
symbols is the frame's noise (`mmse::Result::frame_noise`), and `1 / noise` its post-equalisation
SNR. `ModemRX` hands these to the gate in the form the DFE hands its probe error, so `quality_db`
and the block qualities (`fill_block_quality`: the flat-channel SNR with the same coded-bit error
rate, `docs/m110a-quality-gate.md`) are computed as before. The DFE path and its thresholds are
unchanged.

Why the DFE's thresholds do not carry over: the turbo loop decodes exactly far below them, and its
worst block of a long message reads low without an error. 600L, 2 ms 1 Hz, row SNR 7 dB, 300 s,
channel seeds 100, 101, 102: worst block 1.7, 2.3, 1.3 dB, no bit error; the DFE threshold is 3.0.

Where bit errors start (channel seeds 100, 101, 102, 30 s records, SNR stepped down; the reading
is the worst block, then the quality, of that decode):

| Mode, row SNR | Highest worst block among decodes with errors | Lowest worst block of an exact decode at the row SNR |
|---|---|---|
| 600L, 7 dB | 1.6 dB (0 dB, 9 errors) | 1.3 dB (300 s) |
| 1200L, 11 dB | 4.8 dB (truncated record, below) | 7.7 dB (30 s records) |
| 2400L, 18 dB | 6.3 dB (8 dB, 12 errors) | 8.8 dB (600 s) |

So 1200L keeps 4.5 dB (its decode with errors at 3.2 dB or less; the 4.8 dB is a truncated record
that `process_messages` refuses by the corroboration of chains). 2400L's worst block of a 600 s
message reads 8.8 dB under the MMSE reading (11.1 dB under the DFE's), under the 8.25 + 0.75 dB
that a settled front chain needs, so every chain was decoded; its block threshold is 7.25 dB, 1.0
dB over the highest read with errors. 600L has no worst-block threshold that parts the two. The
mean of the blocks does: exact decodes at 7 dB read 3.8 dB and up (60 s, seeds 100 to 105; 4.3 dB
for the 600 s of seed 1), every decode with errors 2.5 dB or less (30 s, seeds 100 to 105, at 0
and 1 dB). The quality does not part them (exact at 7 dB: 0.8 to 8.0 dB; with errors: -2.6 to 5.3
dB). 600L under MMSE is therefore held to a quality of 0.0 dB, a worst block of 0.5 dB (a dropout
reads about 0 and fails it) and a mean block quality of 3.2 dB (`judge`). All of this was measured on channel seeds 100 to
105; seeds 1 to 3 were used for the final 600 s runs only.

False accepts (`success=1` with a wrong byte or an extra byte) of `m110a_rx` with the final
thresholds, 20 to 30 s records, seeds 100 to 105, no count of a decode that found no message:

| Test | Runs | Messages | With wrong bytes | Accepted | False accepts |
|---|---|---|---|---|---|
| Wrong mode (a 600L, 1200L or 2400L record forced as another of the three, or as 2400S, 1200S, 600S) | 21 | 39 | 39 | 0 | 0 |
| Noise only (signal 30 dB under the noise, AUTO and the forced mode) | 6 | 0 (no preamble found) | 0 | 0 | 0 |
| Known-bad SNR (10 and 14 dB under the row's) | 18 | 18 | 13 | 0 | 0 |
| Marginal SNR (every SNR step of the sweeps above that put a bit error in the decode) | 33 | 33 | 33 | 0 | 0 |
| Truncated (record cut at 40, 70, 85, 90, 95 percent) | 42 | 42 | 1 | 28 | 0 |
| Total | 120 | 132 | 86 | 28 | 0 |

The 28 accepted truncated decodes are exact prefixes. The one truncated decode with errors (1200L,
11 dB, cut at 90 percent, 66 bit errors in the last block) reads 10.0 dB and a worst block of
4.8 dB, over the 1200L thresholds; it is refused by the corroboration of the chains
(`process_messages`: 3 of 10 chains agree), so the 1200L gate alone is not what stops it. The
600L marginal decodes were run again with the final binary (12 runs, 0 to 1 dB: all `success=0`).
The wrong-mode, noise-only and known-bad runs of 600L and 2400L were run before the last change of
two thresholds (600L quality and mean, 2400L block); their `success` is re-derived here from the
recorded readings (an upper bound: other refusals are ignored), and the 33 pre-check rows and the
two 600 s runs below used the final binary.

## Decode cost (#22)

One decode of a window cost 0.55 s per signal second; `BrainDecoder::decode` filtered the whole
input once per AFC candidate (13 times, twice in AUTO) and `first_preamble_cut` once, to scan the
front of it. The AFC reads under 500 + 288 symbols, so a candidate is now scored on the head of
its filtered input and only the winner is filtered over the whole of it (the same samples, the
same sums); the AUTO mode pass reads the header only; `first_preamble_cut` filters and scans a
piece at a time. Decoded bytes and every stdout field were identical to 91095e1 on 4800S, 300L,
150L, 1200L and 600L records; CPU time of 300L (Poor 5 ms 5 Hz, 34 s): 143 s to 35 s. In the
equaliser (same sums): the BCJR branch metric takes four `exp` per step, not 384; the equaliser
skips the probes, R's products are formed once per symbol, and the channel fit leaves out the
terms of a zero soft mean (before the first decode: all but the probes).

2400L, 2 ms 1 Hz, 600 s, channel seed 1, `m110a_rx` default options on Saga, one CPU:

| | CPU s | wall s | decoded bytes |
|---|---|---|---|
| 91095e1 | 785 | 1485 (loaded host) | sha 96504bb5a115 |
| this branch | 241 | 266 | sha 96504bb5a115 |

0.40 s per signal second against the 0.25 of the target (the 600L row below: 0.50 s). The step tests still decode windows of 20,
80, 161, 322 and 610 s (2.0 decodes of the whole message in all) and the first 30 s; at about 0.19 s
per signal second per decode that is nearly all of the 241 s. Fewer step decodes would change which windows the
end rule sees, so they were not cut here.

Tried and left out: the early stop of the passes and no re-equalising of settled symbols
(`early_stop_freeze.patch` of the equaliser branch). On the 1200L and 2400L records of 20 to 26 s
the early stop never fired (the fade keeps the decisions moving) and the freeze, which keeps the
noise of the pass before the symbol settled, read the quality 10 dB low and failed the gate.

## AUTO mode read (#31)

`110A-150L-2f-5ms-5hz` (paths at 0 and 5 ms, 5 Hz, 5 dB in 3 kHz) was decoded as 4800S at full
length: three messages, no EOM, 17M bit errors. The record is one 150L transmission. The chain
logic of `m110a_rx` (`scan`, `close_chain`) closes a chain of preamble hits after a gap of more than
two frames, and a fade over this channel breaks the 24-frame preamble into several chains. One of
them started at preamble frame 14 and held one hit. The AUTO pass read that one frame's D1/D2 as
(7,6), which the mode table names 4800S, from correlations of 0.24 to 0.55; the pass checked the
common-segment correlation and that the pair is in the table, and nothing else. `process_messages`
then judges whether a chain is part of the front chain's message by the preamble length of the mode
each chain read (`min(front, own)`): a 3-frame mode starts a message of its own, which decodes the
whole window as 4800S. The conformance runner reports the longest message.

MIL-STD-188-110A, Appendix C (C.5.2.2 and Table C-VI, as cited in `mode_detector.h`): every frame of
a preamble carries the same D1 and D2, 32 symbols each, as four repeats of one of the eight 8-symbol
Walsh patterns. A frame read in a fade is one observation of that pair, and the rest of the preamble
is more of them. A read taken from one noisy frame is not the transmitter's mode.

D1/D2 correlations (normalised to 1.0 for a clean frame; 25 s records, channel seed 100, the 11 serial
rows of 110A at the row SNR, `m110a_rx -v`): reads that were right ran from 0.31 to 0.99, the weakest
in the 150L, 300L and 2400L 5 Hz rows' faded frames; reads of a pair outside the table (already refused)
0.24 to 0.55. A scan of 30 seeds of the 150L row, 22 frames each, found 8 frames that read another
pair of the table from correlations under 0.52 (4800S and 1200H among the pairs seen in `m110a_rx`
records, and 1200S, 600H, 2400L, 150S, 2400S, 75NL in the scan). So no threshold on one frame's
correlation parts the two, and the rule asks for a second frame. On noise one pattern's normalised
correlation has a mean square of 1/32: 0.60 is over 3 sigma and 0.50 over 2.8.

The rule (`src/m110a/mode_read.h`, `ModemRXImpl::decode_locked`; m110_lan's live path weighs two
reads instead, docs/110d-appa-lan.md, "Which read names the mode"):

- A read with both correlations at 0.60 or over names the mode, as before.
- A weaker read names it only when a later frame of the same preamble (the frames the later-frame
  search already reads, each on its own) gives the same D1 and D2 with both correlations at 0.50 or
  over.
- Otherwise it is no read, and the path of an unread preamble follows: the 75 bps acquisition, then the
  later-frame search (at least two later frames reading one mode), then "Mode detection failed". An
  unread chain has the 24-frame preamble length in `process_messages`, so it joins the front chain's
  message and decodes nothing of its own.

`m110a_rx` stdout for the 11 serial 110A rows, 25 s records, seed 100, at the row SNR and 10 dB under it,
is byte-identical to 0b815b7. `test_mode_read` (150L, the row's channel, seeds 100, 108 and 124) hands
the receiver the audio from a frame whose own read is a weak wrong pair (1200S, 2400S, 600H): 0b815b7
reports that mode, this branch reports 150L or none.

The streaming receiver (`stream_header`, `m110_lan`) has no later-frame search and is unchanged; its AUTO
pass takes a weak read as before.

## MMSE for 300L and 150L (#33)

300L (x2) and 150L (x4) send each coded bit pair (G1,G2) several times in a row before the
interleaver (MIL-STD-188-110A 5.3.2.3.4, Table XII; `M110ACodec::encode`). `MmseTurbo::run` now sums
the deinterleaved LLRs of a pair's copies for the BCJR, and a copy's extrinsic is the decoder's own plus
its siblings' (`supported()` admits repetition 2 and 4 on BPSK). The soft bits go to the codec as at 600L.
End to end through `m110a_rx`, 120 s, 5 dB, 0/5 ms 5 Hz, channel seeds 100 and 101: 150L 0 of 18,000 bit
errors on both (the DFE: 2,275 and 17,171), 300L seed 100 0 of 36,000. Before the gate below they read success=0: the DFE-era quality and block thresholds of 150L and 300L
sat above what the turbo loop reads (quality 4.5, -0.7 and 5.6 dB; 300L worst block 0.6 dB under 1.75), so
the bytes were delivered with "bytes not trusted".

### Quality gate of 300L and 150L under the MMSE reading

Readings (`m110a_rx`, 30 s records, 0/5 ms 5 Hz rows at the row's 5 dB in 3 kHz and below, channel seeds
100 to 103; seeds 1 to 3 only in the final runs). The reading is the block qualities of the message
(`mean` = their mean, `min` = the worst block); "dB under" is under the row's SNR.

| Mode, SNR | Decode | Quality | Worst block | Mean block |
|---|---|---|---|---|
| 300L, row | exact (4 seeds) | 0.2 to 5.7 | 1.0 to 1.7 | 1.5 to 2.1 |
| 300L, 3 dB under | exact (3 seeds) | -0.7 to 4.2 | 0.6 to 0.9 | 0.8 to 1.1 |
| 300L, 6 to 9 dB under | exact (3 seeds each) | -3.4 to 3.2 | -1.0 to 0.4 | -0.8 to 0.7 |
| 300L, 10 dB under | 18 and 12 bit errors (seeds 101, 102) | -3.6 and 1.1 | -1.3 and -1.4 | -0.9 and -1.2 |
| 150L, row | exact (4 seeds; 60 s: -1.2 worst block) | -0.4 to 4.6 | -0.4 to -0.1 | 0.0 to 0.3 |
| 150L, 3 dB under | exact (3 seeds) | -1.3 to 3.6 | -1.1 to -0.9 | -0.8 to -0.5 |
| 150L, 6 to 8 dB under | exact | -3.4 to 2.4 | -2.5 to -1.5 | -2.3 to -1.1 |
| 150L, 9 dB under and below | no preamble read, no data | | | |

300L: the quality does not part the exact decodes from the two with errors (they read -3.6 and 1.1, inside
the exact range); the worst block and the mean block do, the mean by 0.1 dB at 9 dB under (the exact decode at
-0.8 against -0.9) and by 0.8 dB from 6 dB under. 150L produced no decode with bit errors: the preamble is
lost first (as the DFE note above says for 150 and 300), so there is nothing to part and its floors
sit under every exact read at up to 3 dB under the row, with the worst block and quality loosened for the
long message (a 60 s record's worst block reads 1.4 dB under its mean).

Floors in `modem_rx.cpp` (MMSE reading only; the DFE thresholds are unchanged):

| Mode | Quality | Worst block | Mean block |
|---|---|---|---|
| 300L | -1.0 | -0.5 | 0.0 |
| 150L | -3.5 | -2.5 | -1.0 |

An exact 300L decode at 6 dB under the row or lower, and a 150L decode at 6 dB under or lower, reads
success=0 ("bytes not trusted"): the gate gives up that range to keep the false accepts at zero.

False accepts (`success=1` with a wrong byte or an extra byte) of `m110a_rx` with the final floors, 30 s
records, channel seeds 100, 101, 102, both rows:

| Test | Runs | Messages | With wrong bytes | Accepted | False accepts |
|---|---|---|---|---|---|
| Wrong mode (a 150L record forced as 300L, 600L, 1200L, 2400L; a 300L record forced as 150L, 600L, 1200L, 2400L) | 24 | 48 | 48 | 0 | 0 |
| Noise only (white noise at the record's level, AUTO and the row's mode forced) | 12 | 0 (no preamble found) | 0 | 0 | 0 |
| Known-bad SNR (10, 12 and 15 dB under) | 18 | 32 | 2 messages' worth (the 300L runs of 10 dB under: 18 and 12 bit errors; the others carry no data: AUTO, no mode read) | 0 | 0 |
| Marginal SNR (300L at 11 and 12 dB under, seeds 100 to 103; 150L at 7 and 8 dB under, seeds 100 to 102) | 14 | 29 | 0 (no decode with errors at these steps) | 0 | 0 |
| Truncated (cut at 40, 70, 85, 90, 95 percent) | 30 | 60 | 0 | 60 | 0 |
| Total | 98 | 169 | | 60 | 0 |

The 60 accepted truncated decodes are exact prefixes. 150L at 7 and 8 dB under decodes exactly with the
EOM and reads success=0 (mean -1.5 to -2.3); that is a refused exact decode, not a false accept. The
decode with errors at the margin is the 300L 10 dB under pair listed in the first table: 300L refuses both
(mean -0.9 and -1.2, floor 0.0). The wrong-mode 150L reads of a 300L record (worst block -2.2 to -2.5,
mean -1.7 to -2.1) fail the 150L mean floor of -1.0 and not its worst-block floor; the mean floor is the
test that parts them.

## Short interleaver under the MMSE equaliser

With `Equalizer::MMSE`, `ModemRX` gives the short-interleaver coded modes to the MMSE turbo equaliser
too, in `decode()` and in the stream alike (`mmse_reads` in `api/modem_rx.cpp`):

| Mode | Equaliser with `Equalizer::MMSE` | Switch (default on unless it says off) |
|---|---|---|
| 150L, 300L, 600L, 1200L, 2400L | MMSE turbo | none |
| 600S, 1200S, 2400S | MMSE turbo | `RxConfig::mmse_short`; `m110a_rx --short-dfe`, `m110_lan --rx-short-dfe` |
| 600S, 1200S, 2400S | six passes of it, not four | `RxConfig::mmse_short_six`; `m110a_rx --short-four`, `m110_lan --rx-short-four` |
| 2400S | decoded whole: a span of at least 14 taps either side | `RxConfig::mmse_2400s_wide`; `m110a_rx --short-narrow` ("Span and passes" below) |
| 600S, 1200S | the same span | off by default: `RxConfig::mmse_short_wide`; `m110a_rx --short-wide`, `m110_lan --rx-short-wide` turn it on |
| 150S, 300S | MMSE turbo | `RxConfig::mmse_repeat`; `m110a_rx --repeat-dfe`, `m110_lan --rx-repeat-dfe` |
| 4800S | probe-fitted MMSE without a decoder (`m110a-4800-fading.md`) | none |
| 75S, 75L, 600H, 1200H, 2400V | DFE (75 bps: the Walsh receiver) | none |

With `mmse_short` or `mmse_repeat` off the mode takes the DFE, as it did before. `mmse_repeat` off also returns the block
form's guard of 150L and 300L to 96 LLRs (below).

**Evidence.** The M110A four-core study ran both receivers (`m110a_rx` on a recording, `m110_lan`
live at the over-the-air rate) with and without each change on identical inputs, on ARM64 and x86-64
with the same decode decisions on both. No transmitted mode, payload or channel truth is given to
the receiver.

- 600S, 1200S and 2400S: on 12,182 inputs the recording receiver gained 4,179 exact deliveries and
  the live receiver 4,222, with none lost. Exact deliveries in fading, of 444 per mode, recording
  and live: 600S 153 to 435 and 136 to 431; 1200S 77 to 441 and 72 to 441; 2400S 0 to 419 and 0 to
  426. Nothing was lost in white noise or on a clean channel.
- 150S and 300S on both receivers, with 150L and 300L on the live receiver and the 48-step guard:
  294 gains and no loss on the recording receiver, 730 and none on the live receiver. The live
  receiver of that study read 150L and 300L with the DFE; this tree already read them with the MMSE
  equaliser (#33), so part of the 730 was here before.

**Symbol repetition and the guard between blocks.** 150 and 300 bps send each coded bit pair 4 and 2
times before the interleaver. The block form's BCJR takes the previous block's last deinterleaved
LLRs as its left guard, and the copies of a pair are summed before the decoder, so 96 LLRs were 24
trellis steps at 300 bps and 12 at 150 bps. The guard is now 96 LLRs times the repetition: 48 steps
in every mode (`mmse::Options::repeat_guard`). The whole-record decode has no guard.

**Zero interleave.** 600, 1200 and 2400 bps without interleaving share the short interleaver's D1/D2
(110C 5.3.2.3.4). The DFE path reads which of the two a burst is from the first block's demapped soft
bits (`M110ACodec::select_zero_interleave`). The turbo equaliser deinterleaves inside its loop, so
the receiver now reads it before the first turbo block: the DFE equalises the first interleaver
block alone and the codec judges it (`first_block_zero_interleave`). A zero-interleave burst is then
turbo-decoded without the permutation (`MmseTurbo::set_zero_interleave`). The study had no
zero-interleave input; `test_mmse_short` covers 600, 1200 and 2400 bps, whole and streamed
(`TxConfig::zero_interleave` sends it). Where the DFE cannot decode the first block the burst is
read as short interleave, as on the DFE path.

**Known limits.** These are measured on the study's build and are not yet addressed here.

- CPU. The live receiver's median cost went from 0.39 to 0.93 CPU-seconds per second of audio on one
  Raspberry Pi 4 core (95th percentile 0.55 to 1.08). A 32 s clean 2400S message arrived exact but
  about 5.7 s after the end of the signal, and in fading the live receiver ran at 1.11 to 1.25.
  Since then the equaliser's work on the short-interleaver modes is cut to about a third in the
  block form and `m110_lan` gives such a burst to the DFE where the host cannot keep up
  (`m110a-mmse-stream.md`, "Cost" and "Budget"). That is measured on x86 only; the Pi figures above
  have not been taken again.
- Accepted wrong data. The study's gate read 600S, 1200S and 2400S with the DFE's thresholds on the
  turbo equaliser's own frame noise. Three inputs were newly accepted with wrong bytes (2400S twice
  in fading, 1200S once in white noise at 4 dB), while accepted-wrong deliveries fell overall
  (recording 1,125 to 1,106, live 245 to 202). The white-noise case is the gate reading a floor; it
  is addressed in "Quality gate of the short interleaver" below. The live 2400S case
  (`V-Q401`, 360 right bytes of 512 delivered as complete with no EOM found) is the live receiver
  closing a delivery that ended without the EOM, which the gate does not decide.
- The study's live figures were measured without `DataGrid::absorb_jumps`, which this tree applies
  to every burst the block equaliser reads (`m110a-mmse-stream.md`). On 25 study inputs rendered
  locally (fading, white noise, clean and cut-off; all seven short and repeated modes) the recording
  receiver gives the study build's bytes, verdict and quality on every one. The live receiver
  delivers the same bytes on every one; its quality differs on 8 of them (by 0.4 dB at most), and one
  exact 300S delivery that the study build accepted reads 0.43 dB and is not accepted. With
  `absorb_jumps` taken out, the six of the eight that were run again give the study build's figures
  to the last digit. With both switches off, 8 inputs give the bytes, verdict and quality of the
  tree before this change on both receivers.

### Span and passes of 600S, 1200S and 2400S

Two settings of the equaliser for these three modes, each with its switch:

- **Six passes** (`RxConfig::mmse_short_six`, `mmse::Options::iterations`): six equalise and decode
  passes where every other mode takes four. Both receivers, `decode()` and the stream.
- **The wide span, decoded whole** (`RxConfig::mmse_short_wide`, `mmse::Options::whole_min_span`):
  `MmseTurbo::run()` chooses its span from a wide fit of the first 20 s and keeps the taps that hold
  power there. A path in a fade over that stretch is under the floor and left out for the whole
  record; a short message is all inside that stretch, so the span is whatever the fade left. With
  the setting the span holds at least 14 taps either side of the cursor, the floor the streaming
  receiver's block form always had (`stream_min_pre`, `stream_min_post`:
  `m110a-mmse-stream.md`). It changes `decode()` only. On clean audio the span is 29 taps where it
  is 5 without (`test_mmse_screen`).

Defaults: six passes are on in `RxConfig`, `m110a_rx` and `m110_lan` (`--short-four`,
`--rx-short-four` turn them off). The wide span is on for 2400S decoded whole
(`RxConfig::mmse_2400s_wide`; `m110a_rx --short-narrow` turns it off) and off for 600S and 1200S
(`RxConfig::mmse_short_wide`; `m110a_rx --short-wide` turns it on). `m110_lan` keeps it off for
all three in the whole-record decode a burst falls back to, because no measurement of that
fallback was made with it (`--rx-short-wide` turns it on for all three). The choice per mode comes
from "The standard's channel" below. 150S, 300S and the long-interleaver modes are as they were.

**Evidence: the screening run** (greybeard-pi-cluster, `workloads/mars-suite/m110a-screen`,
`RESULTS.md`, 2026-12-25, Raspberry Pi 4). 516 synthetic inputs from this repository's transmitter:
600S, 1200S and 2400S, clean, white noise at two SNRs and five 2-path fading conditions (2 ms at 2
and 1 Hz, 5 ms at 2 Hz, 0.5 ms at 1 Hz), 24 seeds each. The receivers were the four-core study's
build (4293d72, which this tree's `mmse_short` came from) with one setting changed per cell. Exact
deliveries of 516, against that build's own:

| Receiver | Study build | wide | six passes | both | Lost by both | Accepted wrong, both | CPU, both |
|---|---|---|---|---|---|---|---|
| recording (`m110a_rx`) | 460 | 472 | 488 | 498 | 0 | 0 (study build: 1) | 1.84 times |
| live (`m110_lan`) | 483 | not run | 488 | not run | 0 | 0 (study build: 0) | 1.32 times |

All of the gain is in 2400S fading with 2 ms or 5 ms of delay (recording 50 to 87 of 96, live 74 to
79 of 96) and one 1200S message on the recording receiver; nothing changed on a clean channel, in white noise or at 0.5 ms.
Two passes instead of four lost 69 and 55 messages. The same run tried a smaller noise term on the
equaliser's diagonal, which delivered about as much and accepted wrong messages in fading (3 to 22
per cell); it is not taken here.

Limits of that evidence: one transmitter, synthetic channels, 24 seeds per condition, and a build
that had neither the cheaper form of the equaliser nor the gate of "Quality gate of the short
interleaver" below. The live receiver was not run with the wide span, and 150S and 300S were not
run at all.

**On this tree** (x86-64, the exact replay of four-core study inputs; before is the tree without
the two settings; accepted wrong is a complete message accepted with wrong bytes; CPU is seconds
of computing per second of audio, the whole receiver, on a shared host):

| Set | Receiver | Setting | Cases | Exact | gained | lost | Exact and accepted | Accepted wrong | CPU |
|---|---|---|---|---|---|---|---|---|---|
| 2400S, 2 ms 2 Hz fading, 16 and 20 dB, this repository's transmitter (V-Q320 to V-Q639) | recording | before | 320 | 312 | | | 279 | 0 | 0.248 |
| | | six passes (the default) | 320 | 315 | 3 | 0 | 294 | 0 | 0.252 |
| | | six passes and the wide span | 320 | 317 | 5 | 0 | 300 | 0 | 0.289 |
| the same, V-Q326 to V-Q399 and V-Q486 to V-Q499 | live | before | 88 | 86 | | | 68 | 0 | 0.245 |
| | | six passes (the default) | 88 | 87 | 1 | 0 | 69 | 0 | 0.392 |
| 43 mixed: 3 clean, 7 white noise, 33 fading; 600S, 1200S, 2400S; three transmitters | recording | before | 43 | 42 | | | 37 | 0 | 0.224 |
| | | six passes (the default) | 43 | 41 | 0 | 1 | 37 | 0 | 0.238 |
| | | six passes and the wide span | 43 | 42 | 0 | 0 | 38 | 0 | 0.288 |
| | live | before | 43 | 40 | | | 34 | 0 | 0.209 |
| | | six passes (the default) | 43 | 40 | 0 | 0 | 36 | 0 | 0.317 |

All 160 recording cases at 20 dB are exact with every setting; the gains are at 16 dB (152 of 160
before, 153 with the wide span and four passes, 155 with six passes, 157 with both).

**Lost with six passes alone:** V-Q543 from the KG7HF transmitter (2400S, 2 ms 2 Hz, 20 dB) on the
recording receiver. Four passes deliver it exact and under the gate; six deliver 512 bytes with
one wrong bit, also under the gate (not accepted); with the wide span, four or six passes, it is
exact and accepted. It is the input on which the study's build accepted that same one wrong bit.

Not fixed by either setting: the live receiver still delivers D-D048 (2400S, 2 ms fading, 18 dB)
wrong from two transmitters (138 and 126 wrong bits before, 89 and 69 with six passes, not
accepted either way), and the recording receiver still delivers V-Q401 wrong (272 wrong bits
before, 25 with six passes, 44 with the wide span too, never accepted). On V-Q401 the live
receiver delivered 512 bytes with 136 wrong bits before and with six passes delivers the first 360
bytes right and stops, without an EOM and not accepted.

**The wide span and the gate.** In white noise the wide span moves the gate's readings of a
whole-record decode: `quality_db` reads 0.10 to 0.17 dB higher and the decoder's bits in doubt
fall, several times over on some messages, whether the bytes are right or not. With the wide span
as the default `test_mmse_gate` fails: 1200S at 3.0 dB, seed 6, decodes with 4 wrong bits and
0.094 bits in doubt, under the threshold of 0.1, and is a success (0.203 without the wide span,
0.114 with it and four passes). On 288 more decodes at the edge (that test's signals, seeds 9 to
56: 600S at -0.5 and 0 dB, 1200S at 2.5 and 3 dB, 2400S at 7 and 7.5 dB), whole-record:

| Setting | Exact | Exact and a success | Wrong and a success |
|---|---|---|---|
| before (four passes, the span chosen) | 269 | 180 | 1 |
| six passes | 269 | 180 | 1 |
| the wide span, four or six passes | 270 | 200 and 201 | 3 |

The one before is 1200S at 2.5 dB with 6 wrong bits and 0.081 bits in doubt, which the wide span
accepts too (0.036); the two it adds are 1200S at 2.5 dB with 8 wrong bits (0.993 bits in doubt
without it, 0.028 with) and 2400S at 7.5 dB with 1 wrong bit (3 wrong bits and 2.0 in doubt
without it, 0.002 with). So the wide span passes 20 more right messages at the edge and 2 more
wrong ones, and no threshold on the bits in doubt parts them. Six passes change no whole-record
reading there. The screening run could not see this: its build had another gate, and its
white-noise points are a dB or more above these. These points are our own calibration points and
not a requirement of a standard: "The standard's channel" below puts them on the standard's scale.
The wide span is the default for 2400S only, and with that default `test_mmse_gate` passes
unchanged.

Streamed, the same 288 with six passes against four: 271 exact against 272 (1200S at 3.0 dB,
seed 14, exact with four passes and 8 wrong bits with six, not a success either way), 107 exact
and a success against 106, and no wrong message a success with either. One record with a wrong
byte passes the gate with both (2400S at 7.5 dB, seed 38, 1 wrong bit, 0.006 bits in doubt); the
stream's verdict on that message is not a success.

The CPU figures are of the whole receiver on a shared x86 host. Per block of the stream the
equaliser's own cost with six passes is about 1.5 times that with four (0.069 against 0.046 s per
second of signal at 2400 bps, `test_mmse_screen`), which is what the budget of `m110_lan` is held
against (`m110a-mmse-stream.md`, "Budget": six passes are given up before the turbo equaliser is).
No ARM64 measurement of this tree has been made.

### The standard's channel: 600S, 1200S and 2400S at the conditions of Table XX

**What the standards require.** MIL-STD-188-110B 5.3.2.5 and Table XX (the same eleven rows are
Table XVI of 5.3.2.5 in the library's `MIL-STD-188_110C.pdf`; `conformance/tables/README.md`
records that 110A Table XX has the same rows) state the coded bit error rate of the serial tone
at the data output, "employing the maximum interleaving period", on a Watterson simulator: two
independent Rayleigh paths of equal mean power, with signal and noise power both measured in
3 kHz. The rows for these rates:

| Rate | Channel | Multipath | Fading BW (two sigma) | SNR in 3 kHz | Coded BER |
|---|---|---|---|---|---|
| 2400 | 1 fixed path | none | none | 10 dB | 1.0E-5 |
| 2400 | 2 fading paths | 2 ms | 1 Hz | 18 dB | 1.0E-5 |
| 2400 | 2 fading paths | 2 ms | 5 Hz | 30 dB | 1.0E-3 |
| 2400 | 2 fading paths | 5 ms | 1 Hz | 30 dB | 1.0E-5 |
| 1200 | 2 fading paths | 2 ms | 1 Hz | 11 dB | 1.0E-5 |
| 600 | 2 fading paths | 2 ms | 1 Hz | 7 dB | 1.0E-5 |

These rows are for the long interleaver. No standard read here states a bit error rate for the
short interleaver, so the settings of this section change no row of the table: they reach 600S,
1200S and 2400S only, and 600L, 1200L and 2400L decode the same bytes with every setting (six
messages each at the row's conditions, no bit error). The serial rows state no test time. For
the Appendix C waveforms 110B C.6 and STANAG 4539 Annex B 4.6.3 state at least 60 minutes on
the fixed path and 5 hours on the fading channel for a BER of 1.0E-5. STANAG 4539 Annex C section
2 describes performance as the SNR at which a waveform gives the BER asked for, at each Doppler
spread and delay. The standards read here define the BER at the data output and give the modem
no part in judging its own output; the check of a delivery is in the layer above (STANAG 5066
Annex C: a 16-bit CRC on each D_PDU header and on its data, and in the reliable mode "only
complete error free C_PDUs" reach the client). The gate of this receiver and `test_mmse_gate`
are therefore our own, and the white-noise points of `test_mmse_gate` are our calibration points.

**The test.** The standard's two channels with the short interleaver: 2 paths, 2 ms, 1 Hz at
the row's SNR, from 3 dB under it to 2 dB over it, and 6 dB over it; and one fixed path in white
noise from the edge of decoding upward. Messages of 4 s of data (300, 600 and 1200 bytes) from
this repository's transmitter, 150 per fading point and 100 per white-noise point. The simulator
is `src/channel/appe_channel.h` (that of `m110d_chan`, which `conformance/simulator/REPORT.md`
checked against Appendix E): Gaussian Doppler spectrum with two sigma equal to the fading
bandwidth, paths scaled to unit total power, noise power set from the mean power of the sent
signal in 3 kHz. It ran at 48 kHz, where 2 ms is 96 samples. The receivers are `decode()` (what
`m110a_rx` decodes a message with) and the streaming receiver in 10 ms pieces with no budget
(the block form of `m110_lan`), both called from a test program, not the two tools. Four settings
decoded whole; the stream has the wide span always, so two settings there.

**At and over the row's SNR** (2 paths, 2 ms, 1 Hz; 600 messages per mode: the row's SNR, 1, 2
and 6 dB over it). Accepted wrong is a complete message with wrong bits that is a success; cut
short is a message that ends early, with every delivered byte right, and is a success:

| Mode | Receiver | Setting | BER | Exact | Exact and a success | Accepted wrong | Cut short, a success | CPU |
|---|---|---|---|---|---|---|---|---|
| 2400S, 18 to 24 dB | whole | four passes, span chosen | 1.5E-3 | 542 | 535 | 3 | 4 | 0.112 |
| | | six passes | 1.0E-3 | 566 | 557 | 3 | 4 | 0.127 |
| | | wide span | 5.9E-4 | 575 | 570 | 1 | 0 | 0.164 |
| | | six passes and wide span (default) | 1.6E-4 | 593 | 591 | 0 | 0 | 0.200 |
| | stream | four passes | 9.3E-5 | 595 | 532 | 0 | 0 | 0.130 |
| | | six passes (default) | 5.8E-5 | 596 | 539 | 0 | 0 | 0.156 |
| 1200S, 11 to 17 dB | whole | four passes, span chosen | 4.9E-4 | 592 | 592 | 0 | 1 | 0.104 |
| | | six passes (default) | 4.7E-4 | 593 | 593 | 0 | 1 | 0.113 |
| | | wide span | 4.7E-4 | 594 | 593 | 1 | 1 | 0.158 |
| | | six passes and wide span | 4.6E-4 | 595 | 595 | 1 | 1 | 0.188 |
| | stream | four passes | 4.7E-4 | 595 | 554 | 0 | 1 | 0.115 |
| | | six passes (default) | 4.7E-4 | 595 | 554 | 0 | 1 | 0.135 |
| 600S, 7 to 13 dB | whole | four passes, span chosen | 2.0E-3 | 593 | 565 | 0 | 3 | 0.096 |
| | | six passes (default) | 1.9E-3 | 594 | 565 | 0 | 3 | 0.102 |
| | | wide span | 2.0E-3 | 594 | 570 | 0 | 3 | 0.151 |
| | | six passes and wide span | 1.9E-3 | 594 | 570 | 0 | 3 | 0.178 |
| | stream | four passes | 1.9E-3 | 595 | 512 | 0 | 3 | 0.106 |
| | | six passes (default) | 1.9E-3 | 593 | 512 | 0 | 3 | 0.123 |

CPU is seconds of computing per second of signal for the decode alone, on a shared x86-64 host.

**BER against SNR, 2400S decoded whole** (150 messages, 1,440,000 bits per point):

| SNR | 15 | 16 | 17 | 18 (the row) | 19 | 20 | 24 |
|---|---|---|---|---|---|---|---|
| four passes, span chosen | 6.2E-3 | 3.5E-3 | 2.1E-3 | 2.5E-3 | 1.3E-3 | 1.2E-3 | 1.0E-3 |
| six passes | 2.8E-3 | 2.2E-3 | 1.3E-3 | 1.7E-3 | 7.9E-4 | 7.9E-4 | 8.1E-4 |
| wide span | 4.5E-3 | 2.3E-3 | 7.5E-4 | 1.2E-3 | 5.3E-4 | 4.2E-4 | 1.9E-4 |
| six passes and wide span | 2.5E-3 | 1.5E-3 | 3.1E-4 | 6.1E-4 | 2.2E-5 | 2.8E-5 | 0 |
| stream, four passes | 6.4E-4 | 4.1E-4 | 2.9E-4 | 2.1E-4 | 6.5E-5 | 5.8E-5 | 4.0E-5 |
| stream, six passes | 5.3E-4 | 2.8E-4 | 2.3E-4 | 6.5E-5 | 6.5E-5 | 5.8E-5 | 4.2E-5 |

With four passes and the span chosen the whole decode has a floor near 1E-3 that more SNR does
not take away; with both settings it has no bit error at 24 dB. No setting gives 1.0E-5 at 18 dB
with the short interleaver. For 1200S and 600S the four settings give the same BER at every SNR
(1200S: 1.8E-3 at 11 dB, 1E-4 at 12 dB, 1 or 2 wrong bits in 720,000 at 13 dB, none at 17 dB;
600S: 4.2E-3 at 7 dB, 1.8E-3 at 9 dB, none in 360,000 at 13 dB), and most of their bit errors at
and over the row's SNR are the bytes of messages cut short.

**One fixed path, white noise.** 2400S at 10 dB, the row's SNR: no bit error in 960,000 bits and
100 of 100 messages a success with every setting, whole and streamed; the same at 9 and 11 dB.
Under it, at 7, 7.5 and 8 dB (300 messages), a message with 1 to 6 wrong bits is a success 11
times with four or six passes and 12 times with the wide span, and exact messages that are a
success go from 193 to 211 with the wide span. 1200S and 600S have no fixed-path row. 1200S has
no bit error in 480,000 bits at 4, 5 and 6 dB, 4 wrong bits at 3 dB and a BER of 9E-5 at 2.5 dB;
600S has none from 1 dB up. The points of "The wide span and the gate" above (1200S at 2.5 and
3 dB, 600S at -0.5 and 0 dB, 2400S at 7 and 7.5 dB) are therefore at the edge of decoding, under
the SNR where the BER is 1.0E-5, and 2400S there is 2.5 to 3 dB under its row.

**The choice.**

- `decode()`, 2400S: six passes and the wide span. At and over the row's SNR it has a tenth of
  the bit errors (944 against 8692 in 5,760,000), 593 exact messages of 600 against 542, and no
  accepted wrong message against 3. Under the row (15 to 17 dB) it accepts 3 wrong messages of 450
  against 4, and in white noise under the row 12 of 300 against 11.
- `decode()`, 1200S and 600S: six passes, the span chosen. The wide span gives the same BER,
  costs half as much computing again, and for 1200S the gate accepts wrong messages that it
  refuses without it: one at 13 dB (2 wrong bits, exact without the wide span), which is over
  the row's SNR, and with six passes three more at 8 and 10 dB (7, 23 and 36 wrong bits).
- The stream: six passes. The BER is the same or lower (2400S at 18 dB: one message), 7 more
  exact messages of 600 are a success for 2400S, no wrong message is a success at or over the
  row's SNR with either, and it costs a fifth more computing. Under the row it adds one accepted
  message with 1 wrong bit (2400S, white noise, 8 dB; `decode()` accepts the same one) and one
  message cut short (1200S, 8 dB).

**Found on the way, with every setting.** A message whose end is in a fade is delivered short
and is a success (1200S: 450 of 600 bytes at 8 to 11 dB; 600S: 135 or 225 of 300 bytes at 6 to
9 dB; 2400S whole: 1080 of 1200 bytes at 15 to 24 dB without the wide span, at 15 and 16 dB with it). On 2400S in fading
the whole decode has sixteen times the bit errors of the stream with four passes and the span
chosen, and three times with both settings.

**Limits.** 10 minutes of data per point and mode against the hours the standards state for
1.0E-5: with 360,000 to 1,440,000 bits per point one wrong bit is 0.7E-6 to 2.8E-6, so a BER of
1.0E-5 is 4 to 14 wrong bits and is not resolved at 600S; where no bit was wrong the 95% bound is
3 divided by the bits. Messages of 4 s, not a continuous hour: a message lost at its end counts
all its missing bits. One transmitter, one simulator of our own, 48 kHz not 9600 Hz, no radio
filter, x86-64 only. The two tools add a front end (`m110a_rx`) and a budget (`m110_lan`) that
this test does not run. The exact replay above, run again with `m110a_rx` at this default:
317 of the 320 2400S fading inputs exact, 300 exact and accepted, and 42 of the 43 mixed inputs
(V-Q543 is exact again; V-Q401 is still wrong and not accepted), no wrong message accepted. The whole-record fallback of `m110_lan` was not measured.

### Quality gate of the short interleaver

**What was wrong.** The turbo equaliser holds the noise of its filter between 0.002 and 0.2 of the
received power (`update_noise`). Where the signal carries more noise than that, under about 5 dB in
3 kHz, the filter gain `mu` is computed with too little noise, and the frame noise `(1 - mu) / mu`
that the gate reads (`mmse::Result::frame_noise`) stops following the signal: in white noise it
reads `1 / 0.2` of the signal's share of the power and no less, however wrong the decode. Read
against the DFE's thresholds, every 600S decode down to -2 dB and every 1200S decode at 1 and 2 dB
sat at the threshold or over it. Readings of `m110a_rx` (mARScom transmitter, `m110d_chan` white
noise, 512 bytes, six seeds per step, SNR in 3 kHz; the frame-noise reading is the quality the gate
read before):

| Mode, SNR | Decodes with bit errors | Quality on `frame_noise` (DFE threshold) | Quality on `frame_noise_fit` | Worst block on `frame_noise_fit` |
|---|---|---|---|---|
| 600S, -2 dB | 4 of 4 (2 read no data) | 3.3 to 3.8 (2.75) | -1.4 to -0.8 | -2.2 to -1.7 |
| 600S, -1 dB | 2 of 6 | 3.9 to 4.3 | -0.2 to 0.3 | -0.9 to -0.5 |
| 600S, 0 dB | 0 of 6 | 4.4 to 4.8 | 0.8 to 1.2 | 0.2 to 0.6 |
| 600S, 1 dB | 0 of 6 | 4.9 to 5.2 | 1.8 to 2.2 | 1.2 to 1.6 |
| 1200S, 0 dB | 6 of 6 (216 to 512 bit errors) | 3.5 to 4.4 (5.0) | -0.6 to 0.3 | -1.8 to -0.3 |
| 1200S, 1 dB | 5 of 6 | 4.9 to 5.2 | 1.5 to 2.1 | 0.5 to 1.7 |
| 1200S, 2 dB | 3 of 6 | 5.4 to 5.7 | 2.9 to 3.3 | 2.3 to 2.9 |
| 1200S, 3 dB | 0 of 6 | 5.8 to 6.0 | 3.9 to 4.3 | 3.4 to 3.9 |
| 1200S, 4 dB | 0 of 6 | 6.1 to 6.3 | 5.0 to 5.3 | 4.4 to 4.9 |
| 2400S, 6 dB | 5 of 6 | 6.8 to 7.0 (7.75) | the same | 6.3 to 6.6 |
| 2400S, 7 dB | 1 of 6 | 7.7 to 8.1 | the same | 7.4 to 7.8 |
| 2400S, 8 dB | 0 of 6 | 8.8 to 9.3 | the same | 8.5 to 8.9 |

In the stream the noise is estimated per block against the power of the block's window, so a faded
block of a stronger signal reads the same floor. 2400S decodes where the bound does not hold, from
about 6 dB up; under that its reading stops at the floor too (at 5 dB the frame-noise quality read
7.4 to 7.6 dB with every decode wrong).

**What the gate reads now: the noise.** For 600S, 1200S and 2400S (`mmse_fit_gate` in
`api/modem_rx.cpp`) the gate reads `mmse::Result::frame_noise_fit` (`BlockOut::frame_noise_fit` in
the stream): the output noise of the same filter with the residual of the channel fit in the
bound's place, `(1 - mu) / mu + (residual - filter noise) |x|^2 / mu^2` for filter `x`, the second
term only when the residual is the larger. The residual is what the fit leaves of the received
symbols once the probes and the decoded symbols are taken out, so it comes from the received signal
and rises when the decode does not fit it. Where the bound does not hold the noise down the two
readings are equal (2400S from about 6 dB up; at 5 dB it now reads 5.7 to 6.0 dB). The equaliser
itself is unchanged: its filter, its soft bits and the bytes it decodes are those of before. Raising
the bound instead was tried on ten of these inputs and changed no decode with errors into an exact
one.

The equaliser's cheaper form (`m110a-mmse-stream.md`, "Cost") has no filter `x` per symbol to sum:
it reads every symbol of a span from one banded factor. There `x` is solved back from the factor
over the rows the symbol is read from and 32 rows before them (`filter_span`), only on the last
pass and only where the residual is the larger, and `|x|^2 / mu^2` is `|x|^2 / a^2` for the
symbol's `a = h^H G^-1 h`. Over the white-noise inputs of `test_mmse_gate` the sum is short of the
whole one by at most 1.4e-11 of itself. The thresholds above were set on the earlier form; with
the cheaper one `test_mmse_gate` and `test_mmse_form` pass unchanged.

In white noise the new reading is about the SNR in 3 kHz plus 1 dB (Es/N0 at 2400 symbols/s) on a
recording. The stream, whose noise is estimated block by block, reads the same at 600S, 0.1 dB
less at 1200S (0.5 dB at most) and 0.7 dB less at 2400S (1.6 dB at most), over 461 inputs both
paths decoded exactly.

**What the gate reads now: the bits in doubt.** One step of SNR over the point where the reading
says "noise", a decode is exact in most messages and carries one error event of a few bits in the
rest, and both read the same noise: at 1200S and 3 dB, 2 decodes of 16 had 3 wrong bits at a
quality of 3.9 dB, the 14 exact ones 3.7 to 4.3 dB. A threshold over that step refuses the exact
decodes with the wrong ones (38 of 40 exact decodes at 3.3 dB, tried and withdrawn); a threshold
under it accepts the wrong ones.

The turbo loop's last BCJR pass already holds what parts them: the a-posteriori LLR of every info
bit (`mmse::Result::info_llr`, `BlockOut::info_llr`). `1 / (1 + exp |LLR|)` is the decoder's own
probability that the bit is wrong; where the delivered bit is not the LLR's own decision it is the
rest of 1 (the bytes come from the Viterbi decoder's reading of the last pass's soft bits, which
differs from the BCJR's in a few bits near the SNR the mode decodes at). The sum over the bits of an
interleaver block is the number of wrong bits the decoder expects there, the block's bits in doubt:
`DecodeResult::block_bit_doubt`, in the stream `BlockRecord::bit_doubt` over the bits of the
record's bytes. `success`, and `passes` of a record, also need at most `MMSE_SHORT_BIT_DOUBT`,
0.1 bits, in every block (`bit_doubt_max`, `bit_doubt_threshold`). Details:

- The LLRs were formed with the filter's bounded noise. Where the fit's residual is the larger they
  are scaled by filter noise over residual, as the noise reading is; without it two 600S decodes
  with 7 and 15 wrong bits at -1 dB read 0.01 and 0.02 bits in doubt on the LLRs alone, with it 0.7
  and 1.3.
- The bits counted are the message's: the bytes delivered and, when it was found, the EOM word.
- In the stream a block's BCJR pass has nothing after the block's last bits, and the next block's
  pass, which reads them again as its guard of 48 trellis steps, has nothing before the guard's
  first. The last 32 bits of a block take the surer LLR of the two passes. A record carries bytes
  decided at least 75 bits before the end of its block, so its bits are settled when it is made.
- A record that fails on its bit doubt is below the quality gate as one that fails on a threshold:
  `m110_lan` delivers it with the "BELOW THE QUALITY GATE" line, which names the bits in doubt, or
  with `--rx-strict-quality` ends the delivery there.

Read on 578 white-noise inputs of the kind above (each on a recording and in the stream; 198
decodes with bit errors, 939 exact): no decode with bit errors reads under 0.11 bits in doubt (the
lowest: 600S in the stream at -1 dB, 6 and 10 wrong bits, 0.11 and 0.16, at a quality of -0.1 dB
and less), and those that clear the noise thresholds below read 0.18 or more (1200S at 3 dB: 0.18,
0.33, 1.03, 1.26; 600S at 0 dB: 2.2; 2400S at 8 dB: 5.8). Of the 733 exact decodes that clear the
noise thresholds 18 read over 0.1, and of the exact decodes at 1200S 3.3 dB and 600S 0.3 dB, 3 of
160. The six wrong bits of the study's 2400S input at 8 dB (`T-B-2400S-awgn-+8-70001.mars.m110d_chan`, accepted on a
recording at a quality of 9.2 dB, by the DFE path as well) are bits the BCJR pass had right and
the Viterbi decoder read otherwise: 5.8 bits in doubt, and no longer a success.

**Noise thresholds.** With the bit doubt refusing the error events, the noise thresholds of 600S
and 1200S (`MMSE_600S_*`, `MMSE_1200S_*`) sit where the DFE's sat in SNR, under the step and not
over it: under the exact decodes at 600S 0.3 dB and most at 1200S 3 dB, and over the SNR where
most decodes carry bit errors, so a decode with errors must pass both readings to be a success
(the lowest bits in doubt of a wrong decode, 0.11, are under the noise thresholds by 0.8 dB).

| Mode | Quality | Worst block | Decodes with bit errors, one step under: highest read (quality, worst block) | Lowest exact read, recording and stream | Study's nominal point: lowest live read |
|---|---|---|---|---|---|
| 600S | 0.7 | 0.3 | -0.5 dB: 0.6, 0.0 | 0.3 dB: 0.8, 0.5 | 1 dB: 1.3 (27 inputs) |
| 1200S | 3.5 | 3.0 | 2 dB: 3.2, 2.7 | 3.3 dB: 3.9, 3.65 | 4 dB: 4.3 (80) |
| 2400S | 7.75 (the DFE's) | 8.0 (the DFE's) | 7 dB: 8.2, 7.9 | 8 dB: 8.2, 7.9 | 8 dB: 7.8 (30; 25 a success) |

150S, 300S and the long-interleaver modes keep the `frame_noise` reading and have no bit doubt:
the long modes' thresholds were set on that reading, and 300S in white noise from -6 to -4 dB read
no data at all in 15 of 15 inputs (the preamble is lost before the decode goes wrong).

**Measured.** 311 inputs (the thresholds and the 0.1 bits were chosen with these and the 267 other
white-noise inputs counted above in view, so this is a description, not a test; mARScom transmitter,
`m110d_chan`, 512 bytes): white noise at five SNR steps round each mode's threshold SNR, eight seeds
(40 per mode), and 2-path fading (2 ms and 2 Hz at three SNRs, 1 ms and 0.5 Hz at one; 60 to 66 per
mode). "File" is `m110a_rx`; "stream" is `ModemRX` fed in pieces with `m110_lan`'s configuration.
"Stock" is the DFE on these modes (5c4f472), "before" the turbo equaliser with the DFE's thresholds
on `frame_noise`. Exact counts decodes whose bytes are the payload; accepted is `success` (in the
stream with every record passing).

| Channel, mode, path | Inputs | Stock: exact / accepted exact / accepted wrong | Before | Now |
|---|---|---|---|---|
| White, 600S, file | 40 | 23 / 22 / 2 | 27 / 27 / 7 | 27 / 21 / 0 |
| White, 600S, stream | 40 | 22 / 21 / 3 | 27 / 27 / 6 | 27 / 20 / 0 |
| White, 1200S, file | 40 | 25 / 22 / 0 | 27 / 27 / 6 | 27 / 21 / 0 |
| White, 1200S, stream | 40 | 24 / 22 / 0 | 26 / 24 / 2 | 26 / 22 / 0 |
| White, 2400S, file | 40 | 30 / 28 / 3 | 32 / 24 / 0 | 32 / 24 / 0 |
| White, 2400S, stream | 40 | 31 / 29 / 2 | 34 / 24 / 0 | 34 / 24 / 0 |
| Fading, 600S, file | 60 | 4 / 2 / 0 | 54 / 9 / 0 | 54 / 31 / 0 |
| Fading, 600S, stream | 60 | 2 / 2 / 0 | 54 / 15 / 0 | 54 / 29 / 0 |
| Fading, 1200S, file | 65 | 3 / 2 / 1 | 58 / 30 / 1 | 58 / 48 / 1 |
| Fading, 1200S, stream | 65 | 1 / 1 / 1 | 59 / 28 / 0 | 59 / 39 / 0 |
| Fading, 2400S, file | 66 | 0 / 0 / 1 | 62 / 46 / 0 | 62 / 46 / 0 |
| Fading, 2400S, stream | 66 | 0 / 0 / 1 | 65 / 37 / 0 | 65 / 37 / 0 |

No input that decoded exactly before decodes otherwise now, on either path. The one decode still
accepted with wrong bytes (1200S, 1 ms and 0.5 Hz at 10 dB) is 62 bytes short with no EOM found,
quality 11.5 dB and no bit in doubt: a message cut short, which the gate does not decide; stock
accepts two of the same kind.

Between the steps of that table, 40 further seeds each ("before" accepts every exact decode here,
having no threshold in the way, and none of its decodes is wrong at these points):

| Mode, SNR, path | Stock: exact / accepted exact / accepted wrong | Before | Now |
|---|---|---|---|
| 600S, 0.3 dB, file | 39 / 39 / 1 | 40 / 40 / 0 | 40 / 39 / 0 |
| 600S, 0.3 dB, stream | 40 / 40 / 0 | 40 / 40 / 0 | 40 / 40 / 0 |
| 600S, 0.6 dB, file and stream | 40 / 40 / 0 | 40 / 40 / 0 | 40 / 40 / 0 |
| 1200S, 3.3 dB, file | 40 / 39 / 0 | 40 / 40 / 0 | 40 / 39 / 0 |
| 1200S, 3.3 dB, stream | 40 / 39 / 0 | 40 / 40 / 0 | 40 / 39 / 0 |
| 1200S, 3.6 dB, file and stream | 40 / 40 / 0 | 40 / 40 / 0 | 40 / 40 / 0 |
| 2400S, 7.3 dB, file | 37 / 37 / 3 | 39 / 23 / 0 | 39 / 22 / 0 |
| 2400S, 7.3 dB, stream | 36 / 36 / 4 | 39 / 0 / 0 | 39 / 0 / 0 |
| 2400S, 7.6 dB, file | 38 / 38 / 2 | 40 / 40 / 0 | 40 / 37 / 0 |
| 2400S, 7.6 dB, stream | 38 / 38 / 2 | 40 / 0 / 0 | 40 / 0 / 0 |

On the live receiver (`m110_lan`, the study's inputs at its nominal points): 600S at 1 dB 27 of 27
exact and a success, 1200S at 4 dB 80 of 80, 2400S at 8 dB 30 exact and 25 a success (26 before:
the stream decode of `T-B-2400S-awgn-+8-70001`, exact, reads 0.14 bits in doubt).

**What it costs.** An exact decode the decoder itself doubts is not a success: in white noise at
the step where the mode starts to decode, 1 in 40 at 600S and 1200S and 3 in 40 at 2400S (the
tables above), none in the fading set. The bytes are still delivered; the verdict says they are not vouched for. 2400S in the stream
is no success under about 8 dB in white noise, where its block reading is under the DFE's 8.0 dB;
that is as before and is left so (thresholds of 7.5 and 7.25 dB would pass 83 of 104 exact stream
decodes from 7 to 7.6 dB and no wrong one on these inputs, and were not tried in fading). The
readings cost one sum of squares over the filter per data symbol and the LLRs the last BCJR pass
already computes: no measurable CPU (`m110a_rx` on a 1200S message of 512 bytes: 0.81 s of CPU against 0.86 s without them, the best of 12 runs each on a loaded machine).

**Limits.** One simulator and one transmitter. The bit doubt is a probability, not a check sum: a
decode that reads 0.1 bits in doubt is wrong about one time in thirty by the decoder's own account,
and wrong bits the BCJR pass is sure of and the Viterbi decoder agrees with read nothing (none
seen: the lowest decode with bit errors read 0.11). The threshold has little room under that: 0.2
would have passed one wrong decode of these. The last 32 bits of a block in the stream are read from two passes that each lack one side. The
long-interleaver modes and 150S and 300S read `frame_noise`, floor included; their thresholds were
set on that reading and they were not measured again here. The block form's BCJR starts its guard
in state 0 (`detail::bcjr`, called with the guard at its head), which is not the state the block
before left: the guard's first steps read LLRs near 0 on some blocks (seen through 35 of the 48).
That is why the gate takes the surer of two passes there; the decode itself was left as it is.

## What is left

- #22: the step tests of the front chain (windows of 20, 80, 161, 322 and 610 s) and the decode of
  its first 30 s are most of the 241 s. 0.25 s per signal second needs them cut or answered from
  the decode that follows; each is a change of which windows the end rule sees, so each needs its
  own proof on the end of the message.
- 600L, 2 ms 1 Hz, 600 s, channel seed 1: `success=1`, no bit error, 306 s CPU (473 s wall on a loaded host; 1661 s
  before), but all four chains were decoded, none settled. A settled front chain (worst block 0.75
  dB over the 0.5 dB floor) would save three decodes of the whole message.
- The short-interleaver modes under the MMSE equaliser: its CPU cost on the live receiver
  ("Short interleaver under the MMSE equaliser", Known limits), and the error events of a few bits
  the turbo loop leaves in white noise one step over its threshold SNR, where the DFE path decodes
  exactly; some of them are bits its last BCJR pass has right and the Viterbi decoder, which reads
  that pass's soft bits clipped at +/-127, delivers wrong ("Quality gate of the short interleaver").
  The gate refuses them; delivering the BCJR's decisions was not tried.
- The 110A known-bad pre-check (10 dB under the row's SNR) no longer fails on 2400L 2 ms 5 Hz and
  2400L 5 ms 1 Hz (and their 110B and 110D twins): they decode with no error at 20 dB. At 20 dB
  under the row's SNR they fail (3,041 errors for the 5 Hz row, 3 for the 5 ms row, which allows none in 40 s).
