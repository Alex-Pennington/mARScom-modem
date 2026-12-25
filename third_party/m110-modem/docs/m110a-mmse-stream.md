# The MMSE turbo equaliser in the streaming receiver (#47)

`m110_lan` asks `ModemRX` for `Equalizer::MMSE` for every streamed burst, and `ModemRX` chooses by
the mode the preamble names, as the file decoder does: the turbo equaliser for the coded modes from
150 to 2400 bps, long and short interleaver (the short ones since the four-core study:
`m110a-poor-channel.md`, "Short interleaver under the MMSE equaliser", with their switches
`--rx-short-dfe` and `--rx-repeat-dfe`), the uncoded 4800 bps equaliser (`m110a-4800-fading.md`),
the DFE for the rest. Each is decoded **one interleaver block at a time** as the audio arrives. The DFE loses the
former in a 2-path fade: on the Table XX 2 ms, 1 Hz rows the DFE stream path had 246,880 of 720,000
bits wrong (110A 2400L) and 338,174 of 360,000 (110B 1200L), where the file decoder had none.

Standards followed: MIL-STD-188-110D A.5.1.2.8.2.2 (the data "is sent directly to the DTE as it
is decoded from the waveform") and STANAG 4539 Annex B 4.5.5.1 (the receiver delivers as it
decodes); MIL-STD-188-110A 5.3.2.3.4 (the long interleaver is one block of 4.8 s), 5.3.2.3.7
(the message ends at its EOM) and 5.3.2 (the known probes the channel is fitted to). Nothing in
them fixes the equaliser or the size of the lookahead; those are this repo's.

## What changed

| File | Change |
|---|---|
| `src/equalizer/mmse_turbo.h` | `MmseTurbo::run()` is as it was (the whole record). The block form is added next to it: `stream_begin()`, `stream_push()`, `stream_next()` and `BlockOut`. |
| `api/modem_rx.cpp` | `Equalizer::MMSE` streams. `StreamState::mmse` and `eqk` choose the equaliser when the preamble has named the mode, as `decode()` does (`mmse_reads`; any other mode reads with the DFE). Blocks are fed to the Viterbi decoder as `MmseTurbo` gives them; records carry the bytes decided so far. |
| `src/m110a/brain_decoder.h` | `FilteredView`: `DataGrid` reads the filtered input through a view, so a stream can drop what the grid no longer reads (`DataGrid::keep_from`, `BasebandFilter::drop_out_before`). A whole vector converts to a view with base 0. |
| `m110_lan/main.cpp` | Every streamed burst takes `Equalizer::MMSE`. The scanner no longer keeps the audio of a streaming burst. |

## The block form

The whole-record `run()` fits the channel taps of every frame over ±4 frames (`half_win`), runs 4
passes of fit, MMSE equalisation, BCJR per deinterleaved block and soft-symbol update, and sets its
parameters (tap span, carrier offset, tap power profile, noise) from the whole record or its first
48,000 symbols. The block form decodes block n from a **window**:

```
frames:   | L = 6 before | block n (bf frames) | R = 5 after |
soft:     | left from block n-1's decode | decided by the passes | unknown (probes known) |
```

- **Lookahead R = half_win + 1 = 5 frames** (0.1 s at 48 or 40 symbols a frame): the channel fit at
  the block's last frame reads 4 frames on, and the equaliser's interpolation one more. Block n is
  decoded once those have arrived. At the end of the input a whole block is decoded with what there
  is, and `finish()` decides on the last, partial block as it does for the DFE.
- **Left context L = 6 frames**: the fit at the block's first frame reads 4 frames back; their soft
  symbols are those the previous block's last pass left (kept, 6 frames).
- **Passes** (4, as the whole record) fit only the frames the block needs (one before it to one after),
  equalise the block's symbols, run the BCJR over the block and update its soft symbols. The soft
  bits of the last pass go to the ordinary Viterbi path (`M110ACodec::block_viterbi_input`).
- **BCJR guard.** The code is convolutional across the interleaver blocks, and the whole-record
  BCJR crosses a block edge reading the next block's LLRs. The block form prepends the previous block's
  last 96 deinterleaved LLRs (48 trellis steps: `detail::bcjr`'s guard) and has no right guard: the next
  block is not decoded yet.
- **Parameters.** The tap span is chosen from the first window by the whole-record rule
  (`choose_span`), then widened to at least 14 taps either side of the cursor (`stream_min_pre`,
  `stream_min_post`) and kept for the burst. The span is not chosen again, so the floor has to hold
  every path the channel can have: Table XX's longest delay is 5 ms, 12 symbols at 2400 symbols/s, the lock
  may take either path as the cursor, and a path faded through the first window (4.8 s of data) is not
  in the span that window gives. 14 is the 12 and the 2 of margin the whole-record span adds. With the
  floor at 7 (2.9 ms, enough for the 2 ms rows) the 110A and 110B 2400L 5 ms 1 Hz rows failed in the
  stream path on seeds 1 and 2 (31,899 and 47,037 bit errors in 120 s), where file mode had none: the
  whole record picked 14 taps either side and the first window 7 and 14. The carrier offset is taken once, from the first window, and the symbols of every
  window are turned back by it from the record's symbol index. The tap power profile and the noise are
  re-estimated every block from the block's frames, starting from the last block's values.

Memory is the window and the symbols not yet decoded, never the burst: `ModemRX` drops the
input once the baseband filter has it, the filtered samples once the data grid and the extraction
have read them, the data symbols once the equaliser has them and the coherence has scored
them. What grows with the burst is a few bytes per frame (the coherence, the equaliser's noise per frame),
the decided bits and the FEC input: 5 kB a second at 2400 bps.

## Delivery

Records come block by block. A byte goes out once the 40 bits after it are decided (the Viterbi
decision delay is 34 bits and the EOM word is 32: no EOM begins in a byte that has gone), and
only from blocks the signal covers (a block counts when the signal frames reach to within 4
frames of its end, as `finish()` counts). A record's quality is that of the block just decoded
while its bytes straddle the 40-bit hold: the bytes released with it can end in the block before. The block just decoded gives the record its block quality
(`DecodeResult::block_quality_db`, the per-block figure of `docs/m110a-quality-gate.md`, read from the
equaliser's own per-frame noise with the MMSE thresholds), and the first record is out one interleaver
block and the lookahead after the data starts. The record that holds the EOM is the last, with the rest of
the message. The EOM close in `m110_lan` is unchanged: the burst may close 0.5 s after the audio that
decided it. Every byte is delivered; the quality gate is advisory (#39, #40).

The DFE form reports a block when the next one is known to be inside the signal (one interleaver
block later). The MMSE form does not wait for it: a block's own bytes go out at its decode.

A short-interleaver block is 0.6 s (36 frames; 30 at 2400 bps) and the lookahead is the same 5
frames, so the first record of a short mode leaves about 0.7 s after the data starts and one block
is decoded every 0.6 s: 54 turbo decodes in a 32 s message. That is the cost reported under Known
limits in `m110a-poor-channel.md`.

## Trace

`RxConfig::trace` (`m110_lan --rx-trace`, `m110a_rx --trace`) writes one line per event to stderr
for a test harness. It changes no decision and is off by default.

| Line | From | Meaning |
|---|---|---|
| `study file BPS FRAMES` | `ModemRX::decode` | a whole-record turbo decode of a short-interleaver mode; FRAMES is the interleaver block |
| `study block BPS FRAMES` | the stream | one block decoded by the turbo equaliser, for a short-interleaver mode or a mode with symbol repetition |
| `observer eq PATH EQ MODE FRAMES` | `ModemRX` | the equaliser that reads the burst, written by every decode that reaches one, whatever the mode. PATH: `block` (the stream) or `file` (a whole-record decode: `decode()`, and the stream's fallback to it). EQ: `mmse`, `uncoded` (4800S), `dfe`, `walsh` (75 bps, FRAMES 0), or another equaliser's name. MODE: `M2400S`, `M75NS`, ... |
| `observer cut N` | the stream | the input sample the burst is cut at |
| `observer eom N` | the stream | 75 bps: the EOM is heard with N samples in (`ModemRX::eom_heard`) |
| `observer fallback N` | the stream | the burst of N samples is decoded whole at `finish()` |
| `observer why WORD` | the stream | after each `observer fallback`: what the stream did not follow. `config` (the equaliser or AFC asked for), `afc` (no fine AFC candidate), `mode` (no mode read from the frame the stream starts at, and not 75 bps), `header` (the preamble header not read), `frame` (a mode without probes), `equaliser` (no block form) |
| `observer read N` | `m110_lan` | input samples read when the input ended |
| `observer burst ID PATH MODE` | `m110_lan` | the decode of burst ID starts: `stream`, or `whole` (a 75 bps finder burst); MODE as the burst finder read it |
| `observer block ID INDEX POS READ LAST PASSES BYTES` | `m110_lan` | a block record of burst ID: the input sample fed, the samples read, last, passes the gate, bytes |
| `observer end ID FED EOM SUCCESS` | `m110_lan` | the decode of burst ID finished, stream or whole |
| `observer forced ID` | `m110_lan` | the burst goes to the whole-record 75 bps decode |

One burst is decoded at a time, so the `ModemRX` lines between `observer burst ID` and
`observer end ID` belong to that burst. Each delivery is then one of three: `observer eq block ...`
(decoded as it arrived), `observer fallback` with `observer eq file ...` (the stream gave up and the
whole capture was decoded when the burst ended; a `study file` line here is the file decoder's, on
the live path), or `observer forced` with `observer eq file walsh ...`. The M110A four-core study
had 22 live gains with no `study block` line. One is reproduced and is of the second kind: V-Q332
(2400S, 2 ms 2 Hz fade, 16 dB, sent by this repository's transmitter) at the study's pin reads no
mode from the frame the stream starts at,
falls back, and the whole-record turbo decode delivers it exact with `study file 2400 30`. On this
branch the same input streams (`observer eq block mmse M2400S 30`): the burst finder's read of the
preamble is weighed against the decoder's since.

Each line is one write. `m110_lan`'s own log lines were three (prefix, text, newline) on an
unbuffered stderr, so a trace line of another thread could land inside one and no longer begin its
line (`m110_lan: rx: ... dBobserver read 2909040`): `m110_lan/log_line.h`, `test_log_line`.

## The data grid stays put on a path jump

`DataGrid` moves the grid to the stronger path of a two-path channel and back as the two fade (4.75
symbols for 2 ms), dozens of times a minute at 5 Hz. The DFE needs that. The block equaliser's taps
hold both paths, its channel fit does not know the grid moved, and each move shifted every tap under
the fit: 110A-2400L-2f-2ms-5hz read 762 and 1,045 of 288,000 bits wrong (120 s, seeds 1 and 2) and
0 and 0 with the grid left alone. `DataGrid::absorb_jumps` leaves a jump of 12 symbols or less to the
taps (Table XX's longest delay, 5 ms; 8 symbols for the uncoded equaliser, its taps before the
cursor). Sample-by-sample clock tracking and longer jumps are followed. The file decoder's grid is
unchanged.

## Windowed against whole-record

The two do not give the same soft bits. They share the code and the passes, not the parameters
(span, carrier offset, tap power profile and noise: record-wide in the whole form) nor the
lookahead (the whole form has all of it, soft, in every pass; the block form has 5 frames of probes
and unknown data). 

Measured on the 2400L 2 ms 1 Hz fading audio (60 s, 18000 bytes), the bytes of the whole-record
decode and of the streamed decode against the clean decode, with white noise added to the audio
(bit errors, whole / streamed):

| added noise | seed 1 | seed 2 |
|---|---|---|
| none | 0 / 0 | |
| 16 dB | 0 / 0 | 0 / 0 |
| 13 dB | 45 / 8 | 35 / 9 |
| 11 dB | 786 / 80 | 1187 / 92 |
| 10 dB | 3542 / 2177 | 2814 / 2586 |

Measured: on the 2400L 2 ms 1 Hz audio above, streamed and whole-record bytes are equal at 16 dB and
better, and at 13 dB and below they differ, the streamed having the fewer errors. That is not a
property that holds in general. The two are not bit-identical, by construction (record-wide against
per-block parameters, all the lookahead against 5 frames); what is measured is the table above and the
conformance rows below, where both decode with no errors. The whole-record decode in this tree is
byte-identical to the 57 base on all nine of these inputs.

Conformance rows, 120 s, stream and file, data and channel seed n/n, all with 0 bit errors:
110A-2400L-2f-5ms-1hz and 110B-2400L-2f-5ms-1hz (n = 1 to 4), and 110A-2400L-2f-2ms-1hz,
110B-1200L-2f-2ms-1hz and 110D-600L-2f-2ms-1hz (n = 1). The two 5 ms rows are the ones that decide the
tap-span floor (above). Receive time per second of audio (`rx_s` of the record, stream / file): 2400L
0.31 / 0.68 (2 ms) and 0.31 / 1.4 (5 ms), 1200L 0.29 / 0.69, 600L 0.28 / 0.65.

## Tests

- `test_mmse_short` (ctest): 2400S, 1200S, 600S, 300S and 150S through a 2-path fade whose paths
  take turns (each gain passes through zero once a second), 8 s messages, decoded whole and
  streamed: the payload exact with the default configuration, bit errors on both paths with the
  mode's switch off, whose whole-record bytes are `Equalizer::DFE`'s. Zero-interleave 2400, 1200 and
  600 bps through a channel the DFE holds: exact, whole and streamed.
- `test_mmse_geometry` (ctest): the interleaver blocks the equaliser reads, by index arithmetic.
- `test_mmse_stream` (ctest): a 5 ms two-path case for 2400L and 600L, the first path faded to 3% through
  the whole first block (the span is chosen there); it fails with the span floor at 7 and passes at 14.
  Per mode, a message of 3.3 blocks through a 2-path faded channel,
  decoded whole and streamed in 10 ms pieces; the bytes are the payload's and equal, the first record
  is out within one block and the lookahead, the second a block later, the last carries the EOM.
- `conformance/run_line.py <row> --seconds 300 --chan-seed N --rx-path stream`, the rows below.
- The delivery cases and the long burst (the reviewer's harness, real-time feed): the figures are
  in the report on #47.

## Delivery latency

The first record leaves one interleaver block and about 0.4 s after the data starts (11.0 s of audio
for a 2400L burst whose data starts at 5.8 s: `test_mmse_stream`). The DTE packet is one blocking
factor, one interleaver block, and its last bytes wait for the Viterbi decision delay, which needs the
first soft bits of the next block. The first DTE packet of a 2400L burst is therefore two block
times after the data starts, 18.4 s into the audio in the long-burst measurement, the same as the DFE's.
