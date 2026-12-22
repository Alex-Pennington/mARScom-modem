# m110a_rx, 4800 bps uncoded, on the 2-path 0.5 Hz fading row (#34)

Row `110A-4800Z-2f-2ms-0p5hz` (and the 110B and 110D twins): 4800 bps, two equal paths at 0 and
2 ms, 0.5 Hz two-sigma fading, 27 dB, pass line BER 1e-3.

MIL-STD-188-110A 5.3.2 (Table VI, 4800 bps, 8-PSK): the data is not coded and not interleaved, and
every 48-symbol frame carries 32 unknown data symbols and 16 known probe symbols (the scrambled
zero pattern). Uncoded, so there is no decoder to feed back: the equaliser alone decides.

## Where the legacy DFE loses it

60 s records, channel seeds 100 to 102 (never 1 to 3 while tuning), 288,000 bits, pass line 288
errors: the LMS DFE (`FrameDfe`) reads 42,170 (seed 100), 183,412 (101), BER 0.15 and up, the same
as the 42,440 / 38,120 / 42,440 of the Pi short-runs. It trains on the probes and its own free
8-PSK decisions; in a fade a wrong decision trains it wrong, and it never recovers.

## The fix: `src/equalizer/mmse_uncoded.h`

The channel fit and MMSE filter of `mmse_turbo.h` (#21), copied into a new file (that file is
being changed for 300L and 150L), with the BCJR replaced by the symbol posterior:

1. fit the taps of each frame (weighted least squares over 9 frames, tap and slope, prior from the
   power profile), from the probes and the soft symbols so far;
2. equalise each symbol with the MMSE filter that cancels the other symbols' soft estimates (the
   symbol's own prior left out), giving a unit-gain output z and a residual variance v;
3. the posterior of the 8-PSK point from z and v (uniform prior) gives the soft symbol (mean and
   variance) for the next pass.

Ten passes. The last pass's z go to the ordinary demapper. The per-frame residual variance fills
the quality gate's probe-error slot as the MMSE path of the coded modes does.

What the measurements found, one variable at a time (60 s, seed 100, errors out of 288,000):

| Change | Errors |
|---|---|
| first version: 4 passes, tap span chosen from the first 20 s (11 taps) | 6,304 |
| fixed span, 8 taps before the cursor and 12 after (the receiver's grid steps by 4.75 symbols move the taps; a span fitted to the first seconds cut them off), 10 passes | 417 |
| probe positions the receiver leaves out as unknown (the last two frames of an interleaver-block, `block_boundary_probe`) equalised like data instead of left as unmodelled interference; the fit residual at those positions was 0.02 against 0.0001 | 386 |
| fit windows end at the data grid's steps (`BrainDecodeResult::grid_step_frames`) | 47 |

Each grid step (`DataGrid`, "grid step" in the verbose output) moves every tap at once; a fit
window spanning the frame smears both sides and the fit residual runs 20 times its level for
8 frames either side (about 50 bit errors a step). The decoder now reports the step frames and the
fit does not span them.

The new path runs only on a channel the first fit shows to be multipath (more than 5 percent of
the tap power outside the main tap and its neighbours) or varying (standard deviation of the tap
energy over 0.5 s blocks above 0.25 of its mean). Otherwise `run` returns false and the DFE
decodes as before: a single steady path (the 4800 AWGN row) stays byte-identical to a5ab69c. The
new equaliser reads the symbols before the probe-only phase tracker (the tracker disturbs its
fit); the DFE fallback still reads the tracked symbols.

## The live receiver

`ModemRX` runs the same passes one interleaver block (0.6 s) at a time (`stream_advance`): a window of
6 frames of the previous block's soft symbols, the block, and 10 frames ahead. The tap power profile
is carried from block to block (0.8 of the last, 0.2 of this window's) and no carrier offset is taken
out beyond the AFC's. The equalised symbols go where the DFE's went, so delivery, quality and the end
of the message are the DFE stream's. Unlike `run()`, the block form has no `only_if_needed`: a single
steady path is read by it too. On the live path 4800Z-2f-2ms-0p5hz read 0.14 to 0.2 with the DFE.

## Results

Seed 1, 600 s, `conformance/run_line.py ... --seconds 600 --chan-seed 1`, pass line 2,880 errors:

| Row | Errors / bits | rx s (loaded host, 2 cores) |
|---|---|---|
| 110A-4800Z-2f-2ms-0p5hz | 1,051 / 2,880,000 PASS | 920 |
| 110B-4800Z-2f-2ms-0p5hz | 957 / 2,880,000 PASS | 809 |
| 110D-4800Z-2f-2ms-0p5hz | 1,051 / 2,880,000 PASS | 950 |

Zero pre-check, the 33 serial rows: 33 pass. Known-bad pre-check of the six 4800Z rows: satisfied
(first step, 10 dB under, fails each). 120 s seed 1 decoded bytes identical to a5ab69c on 4800S
AWGN, 2400L 2 ms 1 Hz, 1200L, 600L, 300L and 75L. ctest build/bM: the same 15 failures as
a5ab69c (recordings and scipy); appa_lan_dte failed twice at once (a socket race in the test)
and passed on the third run, 121 s.

## Left

- The quality gate (`block_quality_threshold_db` for 4800S, 12.5 dB) sets `success=0` on a faded
  message; the bytes are delivered and scored, and the live receivers treat the gate as advisory
  (the flag only). False-accept check on the 110A row, 60 s, chan seed 100, one decode per SNR:

  | SNR under the row | bit errors / 288,000 | quality_db | success |
  |---|---|---|---|
  | 0 dB | 56 | 25.1 | 0 |
  | 3 dB | 130 | 24.6 | 0 |
  | 6 dB | 338 | 21.0 | 0 |
  | 10 dB | 1,503 | 16.6 | 0 |
  | 15 dB | 10,028 | 11.8 | 0 |

  No decode is accepted, so there is no false accept; the flag reads 0 on this channel at every SNR
  and does not separate a 56-error decode from a 1,503-error one (the worst block of a faded record
  reads low in a deep fade). The gate is kept at 12.5 dB: `quality_db` falls with the errors and is
  the advisory reading on a faded channel. A fading calibration of the block threshold needs a
  study over more seeds and channels than this check.
- Seed 103 of the 60 s record ends the message at 28 s (the end rule reads a deep fade as the end);
  the same on a5ab69c. Not the equaliser.
- Cost: about 0.5 to 0.65 s per signal second on an idle core for the equaliser and the
  surrounding decodes (the DFE path 0.27).
