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
  bits of the last pass go to the ordinary Viterbi path (`M110ACodec::block_viterbi_input`). The
  first pass refines the tap power profile three times in the first block, which starts from a flat
  profile; in a short-interleaver mode once in every later block, which starts from the block
  before's (`stream_profile_passes`; Cost, below).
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

## Cost

The four-core study measured the live receiver with the short modes on this equaliser at a median
of 0.93 CPU-seconds per second of audio on one Raspberry Pi 4 core (0.39 with the DFE), 1.11 to
1.25 in fading, and a 32 s clean 2400S message 5.7 s late. The block form cost the same on every
channel, because its span has the 29-tap floor above: per data symbol and pass it built the
covariance of 33 received rows and factored it (about 14,000 complex multiply-adds), and per frame
and fit it summed the full moment matrices and solved 58 equations.

`MmseTurbo` counts its work in complex multiply-adds at the loops (`mmse::Work`, `work()`); the
count is the same on every host and is what `test_mmse_cost` asserts. What changed, and whether the
output did:

| Change | Output |
|---|---|
| Cholesky column by column on the real and imaginary parts (`chol_solve`); the same terms in the same order | bit-identical |
| The equaliser's covariance is written in its lower triangle only, which is all the factor reads | bit-identical |
| `run()` does not decode after its last pass (the BCJR's output fed a pass that does not run; `Result::bits` had no reader and is gone) | bit-identical |
| Channel fit on the lower triangle: the frame moments are summed for b <= a and mirrored, the normal equations are filled in their lower triangle and factored in place. Before, both triangles were summed and averaged | equal to rounding: the soft bits of all 80 comparisons below are identical, the equalised symbols differ by at most 4e-12 |
| **Block filter** (`Options::block_filter`, `filter_span`): one banded factor of the covariance of a span of 36 frames, every symbol of the span read from it by a short forward solve, its own prior taken out in closed form | changes |
| One profile refinement per block after the first (`stream_profile_passes`), three before | changes (block form) |
| The span is chosen from every 4th frame of the prefix (`span_step`), every frame before | changes only through the profile the span fit leaves (whole-record form) |

The first four rows hold for every mode. The last three are the equaliser's cheaper form
(`mmse::Options::cheaper()`; the defaults of `mmse::Options` are the earlier form). They change the
last bits of a read, and `ModemRX` gives them to the short-interleaver modes only (150S, 300S,
600S, 1200S, 2400S; `RxConfig::mmse_cheaper`, `mmse_options` in `api/modem_rx.cpp`). The
long-interleaver modes keep the filter per symbol and their soft bits. `bench_mmse` and
`test_mmse_cost` measure the cheaper form against the earlier one.

The cheaper form is not free of losses. Above the edge of decoding it delivers what the earlier
form delivers; at the edge, where a message decodes with one seed of noise and not with the next,
about one message in a hundred comes out right with one form and wrong with the other, either way
("At the edge" below). `RxConfig::mmse_cheaper = false` and `m110_lan --rx-mmse-earlier` read with
the earlier form, for comparing the two.

The block filter is the same estimator read from more rows. The filter per symbol
(`filter_each`, still there with `block_filter` off) estimates a symbol from the 33 rows around it
with the taps of the symbol's own time on every row. The block filter estimates it from every row
from the span's start to `post + e2` after it, each row with the taps of its own time. The first
symbol of a span reads exactly the rows `filter_each` reads. With a steady channel the two agree
(equalised symbols within 0.001 on the clean and white-noise cases of `bench_mmse`); in a fade the
block filter reports the lower noise.

Identity of the first four rows was checked with `bench_mmse --legacy --dump` against the tree
before them: 150S, 300S, 600S, 1200S, 2400S, 150L, 300L, 600L, 1200L and 2400L, each clean, in white
noise and through two fading channels (5 and 12 symbols of delay, 1 Hz), whole-record and block
form, 80 outputs.

**The equaliser alone** (`bench_mmse`, the transmitter's symbols through a symbol-spaced channel,
20 s of signal; x86-64, one core, the fastest of three runs on a host busy with other work, so the
times are within some 20%; the work is exact). Seconds of computing per second of signal, and
complex multiply-adds per symbol:

| Mode | Channel | Block form: time before | after | work before | after | Whole record: time before | after | work before | after |
|---|---|---|---|---|---|---|---|---|---|
| 600S | clean | 0.190 | 0.052 | 55773 | 17291 | 0.062 | 0.020 | 9376 | 4090 |
| 600S | white noise | 0.223 | 0.053 | 55773 | 17291 | 0.059 | 0.020 | 9376 | 4090 |
| 600S | fading, 5 symbols | 0.231 | 0.051 | 55773 | 17291 | 0.080 | 0.026 | 12832 | 5670 |
| 600S | fading, 12 symbols | 0.187 | 0.051 | 55773 | 17291 | 0.123 | 0.029 | 23151 | 9759 |
| 1200S | clean | 0.212 | 0.069 | 56157 | 17675 | 0.060 | 0.018 | 9664 | 4378 |
| 1200S | white noise | 0.199 | 0.051 | 56157 | 17675 | 0.057 | 0.016 | 9664 | 4378 |
| 1200S | fading, 5 symbols | 0.218 | 0.052 | 56157 | 17675 | 0.070 | 0.023 | 13120 | 5958 |
| 1200S | fading, 12 symbols | 0.206 | 0.060 | 56157 | 17675 | 0.115 | 0.034 | 23439 | 10047 |
| 2400S | clean | 0.223 | 0.086 | 67798 | 17735 | 0.057 | 0.026 | 8739 | 3975 |
| 2400S | white noise | 0.211 | 0.091 | 67798 | 17735 | 0.049 | 0.030 | 8739 | 3975 |
| 2400S | fading, 5 symbols | 0.219 | 0.072 | 67798 | 17735 | 0.070 | 0.038 | 12773 | 5438 |
| 2400S | fading, 12 symbols | 0.237 | 0.066 | 67798 | 17735 | 0.121 | 0.053 | 24975 | 9173 |

150S and 300S are as 600S (17003 and 17099 per symbol in the block form, 55485 and 55581 before).
The block form's work is the same on every channel because its span is; the whole record's follows
the span it chooses (5, 10 and 17 taps here). Of the 17,300 per symbol of 600S in the block form the
frame moments are 5,600, the normal equations 2,100, their solution 5,200, the filter 4,000 (38,600
before) and the BCJR 400.

**The receiver** (`stream_vs_whole --eq mmse` on 48 kHz audio from the MS-DMT transmitter and the
Watterson simulator: `ModemRX::decode` and the streaming receiver, all of the receiver's work and not
the equaliser's alone; before is the tree at c621e79). Per mode, 2-path fading (2 ms and 2 Hz, and
5 ms and 1 Hz, at two SNRs), white noise at the SNRs where the mode starts to fail, and clean.
"Exact" is messages delivered byte for byte, before/after; a loss is a message exact before and not
after; time is the mean seconds of computing per second of audio:

| Mode | Channel | Cases | Stream: exact | gained | lost | time before | after | Whole: exact | gained | lost | time before | after |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 600S | fading | 64 | 64/64 | 0 | 0 | 0.242 | 0.107 | 64/64 | 0 | 0 | 0.158 | 0.092 |
| 600S | white noise | 32 | 16/16 | 0 | 0 | 0.218 | 0.099 | 15/15 | 0 | 0 | 0.175 | 0.143 |
| 600S | clean | 4 | 4/4 | 0 | 0 | 0.193 | 0.077 | 4/4 | 0 | 0 | 0.085 | 0.060 |
| 1200S | fading | 64 | 62/62 | 0 | 0 | 0.255 | 0.121 | 62/63 | 1 | 0 | 0.182 | 0.116 |
| 1200S | white noise | 32 | 18/18 | 0 | 0 | 0.229 | 0.090 | 18/18 | 0 | 0 | 0.123 | 0.068 |
| 1200S | clean | 4 | 4/4 | 0 | 0 | 0.237 | 0.086 | 4/4 | 0 | 0 | 0.113 | 0.071 |
| 2400S | fading | 65 | 61/63 | 2 | 0 | 0.222 | 0.116 | 57/59 | 2 | 0 | 0.173 | 0.120 |
| 2400S | white noise | 32 | 14/14 | 0 | 0 | 0.191 | 0.094 | 15/15 | 0 | 0 | 0.111 | 0.085 |
| 2400S | clean | 4 | 4/4 | 0 | 0 | 0.225 | 0.081 | 4/4 | 0 | 0 | 0.122 | 0.076 |
| 150S | fading | 62 | 61/61 | 0 | 0 | 0.240 | 0.104 | 60/60 | 0 | 0 | 0.170 | 0.095 |
| 150S | white noise | 32 | 21/21 | 0 | 0 | 0.215 | 0.153 | 18/18 | 0 | 0 | 0.140 | 0.125 |
| 150S | clean | 3 | 3/3 | 0 | 0 | 0.251 | 0.083 | 3/3 | 0 | 0 | 0.077 | 0.046 |
| 300S | fading | 60 | 60/60 | 0 | 0 | 0.236 | 0.105 | 60/60 | 0 | 0 | 0.170 | 0.112 |
| 300S | white noise | 32 | 26/26 | 0 | 0 | 0.200 | 0.129 | 26/26 | 0 | 0 | 0.147 | 0.121 |
| 300S | clean | 3 | 3/3 | 0 | 0 | 0.185 | 0.055 | 3/3 | 0 | 0 | 0.082 | 0.046 |

No delivery was accepted wrong that the tree before did not also accept (9 streamed and 16 whole in
white noise, both trees). Of the messages exact both ways, the quality gate accepted 11 more streamed
and 4 more whole, and 2 fewer whole (600S and 300S in fading, the worst block's quality 0.03 and
0.05 dB under where it was). The quality reported moved by at most 0.3 dB streamed, under 0.1 dB
in 95 of 100; whole, under 0.3 dB in 95 of 100 and by 2.8 dB at most. The times are of a host shared
with other work and say less than the counts above.

**At the edge.** The table above is mostly above the edge, and its "no delivery lost" does not
hold in general. An independent review with new seeds found, in 156 white-noise cases, one 600S
message at -1 dB that the earlier form streamed exact and the cheaper form streamed wrong (both
accepted by the quality gate; the block filter is the cause, `decode()` reads it exact with both
forms), and one 2400S message the other way; and in 48 cases of 2400S on a 4 ms / 2 Hz fading
channel one whole-record loss and one gain. A larger set at the edge, the same audio read by the
DFE, the earlier form and the cheaper form (`stream_vs_whole --eq dfe`, `--eq mmse
--mmse-earlier`, `--eq mmse`), exact deliveries:

| Set | Path | Cases | DFE | earlier | cheaper | cheaper gained | lost | lost against the DFE: earlier | cheaper |
|---|---|---|---|---|---|---|---|---|---|
| White noise: 600S at -2, -1, 0 dB, 1200S at 1, 2, 3 dB, 2400S at 5, 6, 7 dB | stream | 357 | 123 | 184 | 183 | 1 | 2 | 2 | 2 |
| | whole | 357 | 124 | 182 | 182 | 0 | 0 | 3 | 3 |
| Fading 4 ms / 2 Hz: 2400S at 14, 18 dB, 1200S at 8, 11 dB, 600S at 4, 7 dB, 300S at 3 dB, 150S at 1 dB | stream | 139 | 0 | 111 | 114 | 3 | 0 | 0 | 0 |
| | whole | 139 | 0 | 92 | 93 | 1 | 0 | 0 | 0 |

With the review's cases that is 6 streamed messages gained and 3 lost in 700, and 2 and 1 whole:
the two forms are not told apart by these counts, and neither is the other's superset. Both
streamed losses in white noise are messages the DFE does not deliver either; the messages the DFE
delivers and the turbo equaliser does not (2 streamed, 3 whole) are the same with both forms.
`test_mmse_form` holds the two forms against each other on 24 edge messages and 6 in a fade.

A message that comes out wrong at the white-noise edge is often accepted by the quality gate,
with either form: of the 357 streamed, 35 wrong deliveries were accepted with the earlier form
and 36 with the cheaper (3 cases only with the cheaper, 2 only with the earlier), against 14 with
the DFE. In the fading set one whole-record 2400S delivery, wrong with both forms, is accepted
only with the cheaper (quality 8.65 dB). That is the gate's reading of the turbo equaliser's
quality in white noise, not the form's, and it is not changed here.

The long-interleaver modes were tried with the same three changes on 50 fading, 26 white-noise and 5
clean cases: no fading or clean delivery changed, and one 2400L message in white noise at 6 dB, which
the filter per symbol streamed exact (under the quality gate, so not accepted), came out wrong, as
the whole-record form of both trees reads it. That is one loss, so they keep the earlier form: 75
cases of that set, read again, give the bytes and qualities of the tree before, case for case. In the block
form they would cost a third (17,600 to 18,300 multiply-adds per symbol against 55,300 to 67,100).

**A slower core** (`m110_lan` fed in real time, held on one CPU and duty-cycled to a core 3.5 times
slower, about a Raspberry Pi 4; every one of these was read with the turbo equaliser): seconds
after the end of the signal until the last byte was delivered,

| Message | before | after |
|---|---|---|
| 2400S clean, 32 s (9600 bytes) | 12.6 | 1.3 |
| 2400S fading, 32 s | 35.4 | 1.5 |
| 600S fading, 32 s (2400 bytes) | 14.1 | 0.1 |
| 600S poor channel, 512 bytes | 2.3 | 0.8 |

That is an emulation on x86, on a host that was busy. The duty cycle takes the core away from the
process and does not make its computing slower, so the budget below, which is measured in
computing time, does not see it: the emulation shows the lateness, not the budget's choice. No
ARM64 measurement has been made of this change: the figures of the four-core study at the head of
this section are the last from a Pi.

## Budget

A host slower than the figures above still cannot keep up, and a receiver that delivers late has
failed its DTE as surely as one that delivers wrong. `RxConfig::mmse_budget` is the most the turbo
equaliser may cost, in seconds of computing per second of signal, for the streaming receiver to
read a burst with it.

- **The cost is measured in computing time.** `ModemRX::mmse_stream_cost(mode)` decodes four
  interleaver blocks of the transmitter's own symbols in the block form and takes the fastest of
  the last three (the first also chooses the span), timed in the calling thread's computing time
  and not by the clock. A block that shared its core with other work, or ran before the processor
  reached its speed, reads slow; none reads fast. Timed by the clock on a host with every core
  taken four times over, the same measurement read 0.87 where the idle host reads 0.05; in
  computing time it reads 0.05 to 0.07 either way (`test_mmse_budget`). One measurement per frame
  format (2400 bps; 150 to 1200 bps) is kept for the life of the process: 2.4 s of signal, about
  0.15 s of the x86 host below. A caller may measure again, and the lower value is kept. The block
  form's cost does not depend on the channel (same span, same passes), so the transmitter's
  symbols stand for the burst on the air.
- **The equaliser that reads a burst then follows the host.** With a positive budget, a host
  whose cost is near the budget and one well under it read the same burst with different
  equalisers and can deliver differently; so can two runs on a host whose cost is within a few
  percent of the budget. A comparison of receivers across hosts sets no budget, or
  `--rx-mmse-always`.
- **Short-interleaver modes only.** The DFE read them until the turbo equaliser took them and
  still delivers them on a clean or steady channel. The long-interleaver modes have been the turbo
  equaliser's for longer and the DFE loses them in a fade; no cost takes them from it, and their
  cost is reported as 0.
- **Six passes go first.** 600S, 1200S and 2400S take six equalise and decode passes
  (`RxConfig::mmse_short_six`; `m110a-poor-channel.md`, "Span and passes of 600S, 1200S and
  2400S"), which cost about one and a half times the four they took before (0.069 against 0.046 s
  per second of signal at 2400 bps on the x86 host of `test_mmse_screen`). The cost is measured
  with the passes the burst would take. Where six are over the budget and four are within it, the
  burst is read with the turbo equaliser and four passes, exactly as with `mmse_short_six` off;
  only where four are over the budget too is it read with the DFE. So the two extra passes never
  take a burst from the turbo equaliser that four passes would have kept. `StreamSync::mmse_passes`
  reports the passes (0 for a burst the turbo equaliser does not read), and `mmse_cost` the cost
  of those passes (over budget: of four). The format of 150 to 1200 bps therefore has two costs:
  four passes (150S and 300S always) and six.
- **Every block runs all its passes.** There is no early exit: a block that has settled after
  three passes still runs the rest, so the cost measured on the transmitter's symbols is the
  cost of every block of the burst, clean or faded, and the budget's choice at the start holds.
  (The screen that chose six passes did not test an early exit.)
- **The choice is made at the start of the burst** and holds to its end: when the preamble has
  named the mode, before the first data symbol is equalised. Over budget, the burst is read with
  the DFE, exactly as `Equalizer::DFE` reads it (`test_mmse_budget`). No burst changes equaliser
  part way. `StreamSync::mmse_over_budget` and `mmse_cost` report it.
- **`decode()` has no budget.** A recording is not late.
- 0 is no limit and the default of `RxConfig`. A negative budget gives every burst to the DFE,
  the long-interleaver modes too.

`m110_lan` sets the budget to 0.5 (`--rx-mmse-budget F`): the rest of the live receiver took 0.39
of a Pi 4 core in the study, so a turbo equaliser at 0.5 still leaves a tenth of the core.
`--rx-mmse-always` (or a budget of 0) removes the budget and `--rx-mmse-never` (or a negative
budget) gives every burst to the DFE; a budget that is not a number is refused. The cost is
measured when the receiver starts, on a thread of its own, and logged; a burst whose preamble is
read before the measurement has ended waits for it. Every burst the budget concerns logs the choice:

```
rx: the turbo equaliser costs 0.07 s per second of signal at 2400 bps and 0.06 at 600 and 1200 bps with six passes, 0.05 and 0.04 with four (150 and 300 bps: four) on this host; budget 0.50 (--rx-mmse-budget)
rx: burst 3 2400S read with the turbo equaliser, 6 passes: 0.07 s per second of signal on this host, budget 0.50
rx: burst 4 2400S read with the turbo equaliser, 4 passes (six are over the budget): 0.41 s per second of signal on this host, budget 0.50
rx: burst 5 2400S read with the DFE: the turbo equaliser costs 0.62 s per second of signal on this host, over the budget of 0.50 (--rx-mmse-budget)
rx: the turbo equaliser measured again: 0.61 s per second of signal for 2400S on this host (0.41 with four passes)
```

`--rx-short-four` reads 600S, 1200S and 2400S with four passes whatever the budget. After a burst
that was over the budget, or that the budget cut to four passes, `m110_lan` measures again, once the burst is delivered and
at most three times in the life of the process, and keeps the lower value: one slow measurement
costs one burst, not every later one.

The measurement is of the core, not of what else the host is doing. `m110_lan` therefore also
measures how far the decoder is behind the audio clock: the input samples read less the samples
the decoder has taken, at every piece it is given. The most of a burst is logged (`decoder at most
0.03 s behind the input`). A burst read with the turbo equaliser that fell more than 1 s behind
was late, whatever the measurement said, and the next short-interleaver bursts are read with the
DFE (`m110_lan/turbo_hold.h`, `test_turbo_hold`): one burst after the first late one, then the
turbo equaliser is tried again, and each further late burst doubles the hold, to 64 bursts. A host
that cannot keep up settles at one late burst in 65. One that was busy for a while is back with
the turbo equaliser when the hold has run out, and each burst it then keeps up with halves the
next hold. A held burst is logged (`read with the DFE: the decoder fell behind the input with the
turbo equaliser`). The hold does not try four passes first: a burst that was late with six gives
the next ones to the DFE. The long-interleaver modes are not held. An input that arrives faster than its
sample rate (a file, an unpaced pipe: more than 2 s of audio ahead of the clock within 10 s) is
ahead of any decoder, and no burst of it is counted late; the pace is judged anew every 10 s.

Not covered: a burst the stream cannot follow is decoded whole at its end (`observer fallback`),
with the turbo equaliser unless its sync was over budget (and with four passes where the budget
cut it to four); a burst that never synced has no mode to
measure.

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
| `observer budget BPS COST BUDGET OVER` | the stream | with a budget set: the cost held against it at the sync, and 1 when the burst goes to the DFE |
| `observer turbo PATH BPS PASSES BEFORE AFTER` | `ModemRX` | a turbo decode's equalise and decode passes and its span, the taps before and after the cursor. PATH `file`: a whole-record decode. PATH `block`: once per streamed burst, at its first block, whose span the later blocks keep |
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
- `test_mmse_cost` (ctest): the counted work of the block form and of the whole-record form on 600S,
  1200S, 2400S and 600L, under a bound per symbol; one filter per symbol costs at least 2.5 times the
  block form; the work of a block does not grow with the message. No time is asserted.
- `test_mmse_form` (ctest): the cheaper form against the earlier one (`RxConfig::mmse_cheaper`) on
  the same signals, streamed and whole: 600S, 1200S and 2400S in a 2-path fade above the edge all
  delivered by both; over 24 messages in white noise at the edge the cheaper form delivers at most
  one fewer; 600L is the same byte for byte either way.
- `test_mmse_budget` (ctest): the cost measured with every core taken four times over is within 2.5
  times the cost measured idle (it fails with the clock in place of the thread's computing time),
  and measuring again never raises it. A budget no host meets, or half the cost measured, gives the
  burst to the DFE from the first block to the last (the bytes and verdict of `Equalizer::DFE`); a
  budget every host meets, twice the cost measured and no budget give it to the turbo equaliser;
  `decode()` ignores the budget; 600L and 4800S are never over it.
- `test_mmse_screen` (ctest): 2400S, 1200S and 600S on clean audio, whole and streamed, read from
  the trace: six passes and, whole, the span chosen by default (2400S: 14 taps either side,
  and the span chosen with `mmse_2400s_wide` off); 14 taps either side with
  `mmse_short_wide` on; four passes with `mmse_short_six` off; 300S four passes and the span
  chosen whatever the switches; the payload every time. A budget between the cost of four passes
  and of six: the turbo equaliser with four, the bytes and quality of `mmse_short_six` off.
- `test_turbo_hold` (ctest): `m110_lan`'s hold after a late burst: 1, 2, 4 ... 64 bursts on a host
  that cannot keep up, one late burst in 65 from then on, and back to the turbo equaliser on a host
  that was busy for three bursts.
- `appa_rx_budget` (ctest): `m110_lan` with `--rx-mmse-budget` (positive, 0, negative, not a
  number), `--rx-mmse-always` and `--rx-mmse-never`: the lines it logs, the cost measured at the
  start and again after a burst over the budget, and the message delivered as sent.
- `bench_mmse` (a measurement, not a test): the equaliser alone on the transmitter's symbols through
  a symbol-spaced channel; CPU time, counted work and output hashes per mode, channel and form.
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
