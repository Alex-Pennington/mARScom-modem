# m110a_rx ends a message at a Rayleigh fade (false "power step" end)

Plan Step 4 failure cause (plan section 6), found while building the Step 3 runner. Every
110A/110B/110D serial row with fading (all `2f` rows, 8 per edition) is affected.

## Symptom

`conformance/run_line.py 110A-600L-2f-2ms-1hz --seconds 60` (m110d_chan, 7 dB, two paths, 2 ms,
1 Hz) gives 33120 of 36000 errors. `m110a_rx` delivers 360 of 4500 bytes, `eom=0`, and the
message ends 11.7 s into a 68 s signal. The same happens at 40 dB and with no noise.

## Cause

`third_party/m110-modem/m110a_rx/main.cpp`, `Receiver::find_step` and `decide_end` (about lines
527-570). The tool ends a message where "the power steps down and stays down": the 0.3 s and 1 s
before block k must each be at least `STEP_RATIO` (2.0, 3 dB) above every 0.5 s mean of the next
`STEP_HOLD` (40 blocks, 4 s). The comment says a fade "does not" look like this. A two-path
Rayleigh channel with 1 Hz two-sigma Doppler does: a peak is followed by about 4 s of power
more than 3 dB lower. `-v` prints `msg 1 end 11.707 s (power step)` for all four preamble
chains. A Python copy of `find_step` run on the simulator output (0.1 s power blocks) finds the
step at 11.2 s; the receiver adds its end pad. The decoder is not the cause: see experiment 7.

## Experiments (one variable each; 600L, 4500 bytes, m110d_chan seed 1, 9.6 kHz, then the runner front end unless stated)

| # | Change | Result |
|---|---|---|
| 1 | No channel | 4500 bytes, EOM, 0 errors |
| 2 | Two paths, 2 ms, static (0 Hz), 40 dB | 4500 bytes, EOM |
| 3 | Two paths, 1 Hz, 40 dB / 7 dB / no noise | all stop at 11.7 s, 360 bytes: noise is not the cause |
| 4 | One path, 1 Hz fading, 40 dB | stops at 11.5 s, 360 bytes: fading alone is enough |
| 5 | Front end: 96 kHz IQ with 10 kHz offset (as `tools/air.py`) against 48 kHz IQ, offset 0 | both stop at 11.707 s: front end is not the cause |
| 6 | Seeds 2, 3, 4; Doppler 0.1, 0.2, 0.5 Hz (two paths, 40 dB) | ends 61.1 s, full, 56.7 s; 68.2 s (full), 57.8 s, 23.0 s: it depends on the fade draw and rate |
| 7 | Same faded audio, only a 1.5 s slow gain flattening applied (decoder untouched) | `end of input`, 4500 bytes, EOM, 0 errors at 40 dB; 5 of 36000 at 7 dB |
| 8 | Simulator | no clipping (`clipped=0`); gain -0.6 to -3 dB; no start or end transient; 1 s power dips of 5 to 12 dB below median, as Rayleigh fading does |

Experiment 7 also shows the decoder works on this channel: at 7 dB it makes 5 errors in 36000
bits once the end rule cannot fire (a 1 hour BER cannot be judged from this).

## Prior results in the repo

`tests/` and `third_party/m110-modem/test/rx/end_fade.py` test a fade to -12 dB and back over
9 s and a 0.5 s dropout: slow or short fades, not a Rayleigh channel. No 110A BER result over
a Watterson channel at 1 Hz was found in the repo docs.

## Reproduce

    run_line.py 110A-600L-2f-2ms-1hz --seconds 60 --keep      # 33120 of 36000 errors
    m110a_rx -v --format cf32 --rate 96000 --offset 10000 --dial 0 --max-secs 200 rx.iq 2>&1 | grep "msg 1 end"

## For the Step 4 issue

Not a runner fault and not fixed here (no modem source changed). Fix belongs in `find_step`
(a longer hold, a noise-floor reference, or no step rule with a known message length), or the
runner could pass `--expect`-style fixed length if the tool grows one. Until then every fading
serial row fails by truncation, whatever the decoder's BER.
