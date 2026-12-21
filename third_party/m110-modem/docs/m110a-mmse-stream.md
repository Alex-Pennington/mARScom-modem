# The MMSE turbo equaliser in the streaming receiver (#47)

`m110_lan` reads 600L, 1200L and 2400L with `ModemRX` and `Equalizer::MMSE`: the equaliser the
file decoder (`m110a_rx`, `ModemRX::decode`) reads them with, decoded **one interleaver block at
a time** as the audio arrives. The DFE it replaces loses these modes in a 2-path fade: on the
Table XX 2 ms, 1 Hz rows the DFE stream path had 246,880 of 720,000 bits wrong (110A 2400L) and
338,174 of 360,000 (110B 1200L), where the file decoder had none.

Standards followed: MIL-STD-188-110D A.5.1.2.8.2.2 (the data "is sent directly to the DTE as it
is decoded from the waveform") and STANAG 4539 Annex B 4.5.5.1 (the receiver delivers as it
decodes); MIL-STD-188-110A 5.3.2.3.4 (the long interleaver is one block of 4.8 s), 5.3.2.3.7
(the message ends at its EOM) and 5.3.2 (the known probes the channel is fitted to). Nothing in
them fixes the equaliser or the size of the lookahead; those are this repo's.

## What changed

| File | Change |
|---|---|
| `src/equalizer/mmse_turbo.h` | `MmseTurbo::run()` is as it was (the whole record). The block form is added next to it: `stream_begin()`, `stream_push()`, `stream_next()` and `BlockOut`. |
| `api/modem_rx.cpp` | `Equalizer::MMSE` streams. `StreamState::mmse` and `eqk` choose the equaliser when the preamble has named the mode, as `decode()` does (`use_mmse`; any other mode reads with the DFE). Blocks are fed to the Viterbi decoder as `MmseTurbo` gives them; records carry the bytes decided so far. |
| `src/m110a/brain_decoder.h` | `FilteredView`: `DataGrid` reads the filtered input through a view, so a stream can drop what the grid no longer reads (`DataGrid::keep_from`, `BasebandFilter::drop_out_before`). A whole vector converts to a view with base 0. |
| `m110_lan/main.cpp` | 600L, 1200L and 2400L bursts (the mode the scanner read from the preamble) take `Equalizer::MMSE`. The scanner no longer keeps the audio of a streaming burst. |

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
  (`choose_span`), then widened to at least 7 taps either side of the cursor (`stream_min_pre`,
  `stream_min_post`): the Table XX 2 ms path sits 4.8 symbols from whichever path the lock took as the
  cursor, and a path that is faded through the first 5 s is not in the first window's span (measured:
  the first window gave 10 taps, the whole record 15, and the 2400L row failed in the blocks where the
  third tap was strong). The carrier offset is taken once, from the first window, and the symbols of every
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
frames of its end, as `finish()` counts). The block just decoded gives the record its block quality
(`DecodeResult::block_quality_db`, the per-block figure of `docs/m110a-quality-gate.md`, read from the
equaliser's own per-frame noise with the MMSE thresholds), and the first record is out one interleaver
block and the lookahead after the data starts. The record that holds the EOM is the last, with the rest of
the message. The EOM close in `m110_lan` is unchanged: the burst may close 0.5 s after the audio that
decided it. Every byte is delivered; the quality gate is advisory (#39, #40).

The DFE form reports a block when the next one is known to be inside the signal (one interleaver
block later). The MMSE form does not wait for it: a block's own bytes go out at its decode.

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

Where the whole-record decode is exact the streamed one is exact and the bytes are the same.
Where the channel leaves errors the two differ, and the streamed has the fewer: its parameters
follow the channel block by block. They are not bit-identical, and that is by construction
(record-wide against per-block parameters, all the lookahead against 5 frames). The whole-record
decode in this tree is byte-identical to the 57 base on all nine of these inputs.

## Tests

- `test_mmse_stream` (ctest): per mode, a message of 3.3 blocks through a 2-path faded channel,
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
