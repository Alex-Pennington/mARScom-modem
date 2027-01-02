# Conformance runner (plan Step 3)

Plan: greybeard-ale-public#77, section 4 Step 3. Tracking issue: mARScom-modem#2. The runner
takes a row of the performance tables (`tables/`), sends known data through our transmitter, a
channel simulator and our receiver, counts bit errors and writes the section 5 record. It uses
the repo's TX and RX tools as they are and changes no modem source. No MIL-STD clause governs
the runner layout; the pass lines come from the tables, which cite their sections.

Python 3.12, NumPy 2.1 or later (no SciPy). Build the modem once (the runner builds the simulator itself,
into `<build>/conformance/`):

    JOBS=4 sh build.sh build          # or any directory; pass it with --build or CONF_BUILD

## Run one line

    python3 -I conformance/run_line.py 110B-600L-2f-2ms-1hz \
        [--seconds S | --bits N] [--data-seed N] [--chan-seed N] \
        [--sim m110d_chan|codec2] [--precheck zero|known-bad] [--out DIR] [--max-rss-mb MB]

With no override it runs the row's full duration or bit count (`min_duration_s`, `min_bits`;
3600 s where the standard states none, as `tables/README.md` explains). The record goes to
`--out` (default `conformance/runs/`, not committed). Exit codes: **0 pass, 1 fail, 2 run
error** (tool failure, simulator clipping, bad argument), **3 gap** (no TX/RX path for the row,
or the simulator cannot make its channel).

A run with `--seconds` or `--bits` is a short run: the record says `"conformance": false` and
carries the override. Its pass line is `floor(max_ber x bits sent)`, so a short run proves nothing
about the row.

### Memory

The runner keeps no signal in memory: data, audio and IQ are generated, written, read and scored in
fixed-size pieces, the receiver's 96 kHz IQ goes to `m110a_rx` through a pipe, and the bit count
regenerates the seeded pattern as it reads the delivered bytes. `--max-rss-mb N` records the row's
peak resident memory (all its processes together, per stage, in `run_time.memory`) and ends the run
as a run error (exit 2) above N. The modem tools still hold whole signals; `cluster.md` has the
measured numbers and the nodes' needs.

### What a run does

1. Data: the JITC 2047 test pattern where the row's `test_pattern` says so (ITU-T O.153
   2^11-1, x^11 + x^9 + 1, register all ones, output stage 11; `--data-seed` sets the start
   phase). The procedure does not print the polynomial, so this is a reading and is recorded
   as `jitc-2047 (O.153 2^11-1)`. Other rows use PCG64 bytes from `--data-seed`. Bits go out
   MSB first within each byte.
2. Our transmitter, by row family: `modem_tx_wav` (110A serial, Table XX/XVI rows),
   `appc_tx` (Appendix C), `m110d_tx --wid W --il l --superframes 20` (110D Appendix D, 3 kHz,
   20-superframe preamble as Table D-LXIV states). Audio is made at the simulator rate
   (9600 Hz, the 110D E.5.1 rate; 8000 Hz for codec2) and kept under the scratch directory.
3. Channel: `m110d_chan --seed N --snr DB --noise-bw 3000 --path 0:0:D --path DELAY:0:D in out`
   (or `--preset awgn`; static rows use D = 0; Doppler shift rows `--foff +-75`; sweep rows
   `--sweep 75:3.5:-75`). Seed, full command line, tool version and repo commit go in the
   record. A run fails with exit 2 if the simulator reports clipping. The tools' default lead and tail
   silence (0.5 s or less) stay in: the simulator measures SNR over the active span only.
4. Our receiver: `m110a_rx` (IQ built as `tools/air.py` does: 96 kHz, 10 kHz offset),
   `appc_rx`, `m110d_rx`.
5. Errors: **positional alignment**. The receivers deliver the message from its start to its
   end-of-message, so the first delivered bit is the first sent bit. Bits not delivered, and
   bits delivered beyond the sent length, count as errors. Nothing is slid to improve the count:
   a lost or inserted bit makes every bit after it wrong and the row fails. When more than 25
   percent of the bits are wrong the record adds a `slip_hint` (the +-64 bit offset that would
   line the streams up) to help diagnosis; it never changes the count.
6. Pass line: `floor(max_ber x bits sent)` from the table (600L: 2,160,000 bits, 21 errors).
   Errors at or below it pass. `sync` rows (Doppler shift) have no BER line; they pass if the
   message is acquired, EOM is found and every sent bit is delivered. Bit errors are still
   recorded.

The record (`<row>__<class>__d<data seed>c<chan seed>.json`) holds every section 5 field:
edition and row, rate and interleaver, channel settings, simulator name/version/commit/command,
modem repository/commit/build flags and the TX and RX commands, both seeds, bits sent, bit
errors, the pass line, the result, start/end time, host type, and the compute seconds of the
TX, channel and RX steps. It also holds SHA-256 of the data and of the received bytes, so a
repeat can be compared bit for bit. `record_class` is `conformance`, `short-run`,
`cross-check`, `precheck-zero` or `precheck-known-bad`.

Repeatability: the same row, seeds, commit and settings give the same error count and the
same `received_sha256` on the `m110d_chan` path. Everything is seeded and single-threaded.

## The station's receive path (`--rx-path stream`)

`run_line.py ROW --rx-path file|stream` (default `file`, which writes every record exactly as before).
`stream` takes the channel output the file path gets, brings it to 48 kHz (the stations' RTP stream) and
feeds the receivers the stations decode with, by the station tools' own code (`stream_rx.py` imports
`tools/live_110a.py` and `tools/live_110d.py`):

| Rows | Receiver, as `tools/live_*.py` runs it | Input |
|---|---|---|
| serial (110A/110B Table XX) | `m110_lan --rx-in - --rx-fast --rx-max 0 --bind 127.0.0.1 ...` (no `--rx-110d`), the delivery read through the Appendix A DTE (`live_110a.Modem`, `Dte`) | raw s16le 48 kHz, 10 ms pieces |
| Appendix C | `appc_rx --stream-48k --out-dir D` | raw s16le 48 kHz |
| Appendix D | `m110d_rx --stream -v` | a WAV header with a zero data length, then the audio at 8 kHz from `live_110d.Audio` (100 ms pieces) |

Appendix D resampling: `live_110d.py` takes `resample_poly` from scipy, and the runner has no scipy (a bundle
carries NumPy 2, which the system scipy 1.x cannot load; a cluster worker has none). `stream_rx.py` imports
`live_110d.py` with its `scipy.signal.resample_poly` served by `runner_lib.resample_poly`; the station's
`Audio` and `ModemOutput` code runs unchanged. Identity with the station's scipy, measured on 20 s of five App D rows
(WID0 AWGN, WID5 poor, WID10 sweep and +75 Hz shift, WID13 poor; 100 blocks of 4920 s16 samples each of three of them
before rounding, and the whole 8 kHz s16 output of all five): scipy 1.11.4 on NumPy 1.26.4, scipy 1.14.1 (cp312
manylinux x86_64 wheel, sha256 8f9ea80f2e65bdaa0b7627fb00cbeb2daf163caa015e59b7516395fe3bd1e066) on NumPy 2.1.3 and
`runner_lib.resample_poly` on both NumPy versions give the same bytes, with no differing value out of 240000 float64
samples. 1500 random, noise, sine and sparse blocks of the same shape: no differing value. Test:
`StreamAppDResampler` in `tests/test_conformance_runner.py`. The record carries `rx_stream.resample_poly`.

The input goes in as fast as the receiver takes it; `--stream-pace X` feeds at X times real time to check that
a receiver gives the same result. After the audio the feed sends 2 s of zeros (`stream_rx.STREAM_TAIL_S`):
a live stream does not stop with the burst, and without it `live_110d.Audio` and `m110d_rx` lose the end of the
message. Scoring is the file path's: the same pass line, positional alignment and EOM rules. A stream record has
`"rx_path": "stream"`, `rx_stream` (input, pacing, tail), the live receiver's command in `modem.rx_command`,
and the name `<row>__<class>__d<data>c<chan>__stream.json`; a file record has no `rx_path` and its name is
unchanged. The stream receivers deliver what the station would be given: `appc_rx --stream-48k` writes a payload only for a burst it
calls clean, so a burst below its quality gate delivers nothing and the row fails with every bit missing
(`receiver.burst` says why).

`batch.py plan STATE --rx-path file|stream|both` plans each row as a unit per path (`ROW` and `ROW@stream`);
`SUMMARY.md` then has the file and stream result, errors and EOM side by side and marks the lines where they differ.

## Run a table

    python3 -I conformance/run_table.py [--edition 110A,110B,110D] [--rows 'GLOB[,GLOB]'] \
        [--jobs N] [--seconds S | --bits N] [--precheck zero|known-bad] [--out DIR]

Each row runs as its own `run_line.py` process, `--jobs` at a time. It writes `summary.json`
and `summary.txt` beside the records. It never prompts. **Exit code**: 0 every row passed;
2 if any row had a run error; else 1 if any failed; else 3 if the rest are gaps. Step 4
needs exit 0 with no gaps.

`run_table.py --list-gaps` prints the rows (and per-bandwidth parts of rows) the repo cannot
run. The committed list is `gaps.json`.

## Pre-checks

Both are runnable modes of either script and both run before any full run (plan Step 3).

    python3 -I conformance/run_table.py --precheck zero --jobs 5
    python3 -I conformance/run_table.py --precheck known-bad --rows '<globs>'

- `zero`: no channel, 30 s of data, zero errors required on every row.
- `known-bad`: a negative control. It shows that a degraded channel makes the row fail, so the
  scoring can detect failure. The pre-check steps the SNR down from the row's: 10, then 20, then
  30 dB below, and stops at the first step that fails the row. A strong receiver can still pass
  at 10 dB under (the 110A MMSE equaliser passes the 2400L 2 ms 5 Hz and 5 ms 1 Hz rows there), and
  a fixed 10 dB offset would then call the control unsatisfied although the row does fail with
  enough noise. A `sync` row, or a row at 40 dB or more (static-multipath rows at 50 dB; 10 dB below
  those still decodes, and a sync row that keeps sync with errors at 20 dB is not bad enough),
  steps through -10, -20 and -30 dB instead. The pre-check is satisfied when some step fails the
  row. If no step fails it, the pre-check is unsatisfied and the record says so. `--snr-offset N`
  runs the single fixed step N dB below the row's. The record's `precheck` block carries
  `snr_used_db` and `offset_db` (the failing step, or the last step tried), `steps` (offset, SNR,
  bit errors and result of each step) and, when unsatisfied, a `note`. The exit code of a
  pre-check says whether the pre-check is satisfied, so a failing line exits 0. Records committed
  before the stepped rule have no `offset_db` or `steps`: they are single-step records at 10 dB
  (or -10 dB).

Committed pre-check records are in `records/` (`precheck-zero/`, `precheck-known-bad/`). Full
runs go to `conformance/runs/` and are not committed in this task.

## Cross-check with codec2 `ch`

    python3 -I conformance/run_line.py 110B-600L-2f-2ms-1hz --sim codec2 --seconds 120

`--sim codec2` runs a line through codec2 `ch` (drowe67/codec2, pinned to commit
`e39d3f90b64ab2273fc292034e23a773ad026355`) at 8 kHz, with the SNR raised by 3.01 dB as
`simulator/REPORT.md` requires. It is fetched with `git` into `.scratch/` and built there on
first use; nothing from codec2 is committed. It makes AWGN and two-path Rayleigh only (exit 3 for
the other rows), its noise is unseeded (so error counts differ run to run), and its records are
`cross-check` records with `"conformance": false`. It is for spot lines against `m110d_chan`.

## Full-length batch: preservable, resumable, submitted (plan Step 4)

`batch.py` runs the 91 runnable rows (33 serial, 26 Appendix C, 32 Appendix D; 25 gap rows are
listed, not run) as one durable batch, one record each at data and channel seed 1 and the row's full
length (`default_duration_s`; `min_bits` is checked equal to rate x duration, and the plan refuses
a row where it is not). 171.0 signal hours in all. Each row is one `run_line.py` process in its own
process group. Python 3 with the standard library, plus what the runner needs.

    python3 -I conformance/batch.py plan   STATE --build BUILD      # once; commit first (a dirty tree is refused)
    python3 -I conformance/batch.py run    STATE [--cpus N] [--mem-budget-mb MB] \
        [--submit-remote URL --submit-branch BRANCH]                # also the way to resume
    python3 -I conformance/batch.py drain  STATE                    # start nothing new, let running rows finish
    python3 -I conformance/batch.py stop   STATE [--wait]           # end the running rows now
    python3 -I conformance/batch.py status STATE                    # text report; or the screen below
    python3 -I conformance/batch.py verify STATE
    python3 -I conformance/batch.py summary STATE                   # writes STATE/SUMMARY.md
    python3 -I conformance/batch.py submit STATE --remote URL --branch BRANCH   # on demand
    python3 -I conformance/batch_status.py STATE                    # full-screen display, redraws every 5 s

Use `taskset -c ...` before `python3` to keep it to chosen CPUs; `--cpus` defaults to the CPUs the
process may use, `--mem-budget-mb` to 85 percent of the host's memory. `run` exits 0 when every
row is done, 1 when rows are left (drained, stopped, run errors), 2 when it refuses.

**State directory** (`STATE`): `state.json` (the plan: rows longest first, gaps with reasons, modem
commit, runner commit and a hash of `conformance/*.py`, SHA-256 of the seven binaries, the build
dir, the host, the model), `ledger.jsonl` (append-only, fsynced: a `start` and an `end` event for
every attempt), `records/` (verified records), `attempts/<row>.aN/` (log, progress, record, kept for
ever), `status.json`, `SUMMARY.md`, `control/`, `lock`. **One state directory never mixes
commits:** `plan` on an existing directory with other commits or binaries, and `run` from a
checkout or build that differs from the plan, are refused; use a new directory.

**Done.** A row is done only when its record is written to `records/` by temp file and rename and
the ledger holds its SHA-256. On restart a row is skipped only if that record still exists with that
hash, passes the strict record check (`batch_lib.check_record`: schema, row, rate, seeds, bits,
pass line, result follows from the errors, pinned modem commit, clean tree, `m110d_chan`, no home
paths) and was made under the same modem commit, runner commit and binary hashes. Anything else
runs again.

**Stop without losing work.** `drain` starts no new row and lets the running rows finish; `run`
exits with the rows left. `stop` sends SIGTERM to every row (it removes its work directory and
exits 143), waits 8 s, then kills the whole process group, tools included, and records the attempt
as `interrupted`. A row is the unit of work: **an interrupted row restarts from its beginning**, and
every finished row stays. The longest row costs, predicted from the fit below, about 75 minutes of
one CPU (a 3600 s serial row at up to 6.6 GB), so a `stop` loses at most that per running row;
`drain` loses nothing but waits that long. If the batch itself is killed (power, `kill -9`), the
next `run` finds attempts with no `end`, kills any process group still alive, records them as
interrupted and moves any record the ledger does not name into `attempts/orphaned-records/`.
A run error (exit 2) is retried twice in the same `run`; a row whose memory guard trips is retried
with 1.5 times the limit. Every attempt, failed or not, keeps its `attempts/<row>.aN/` directory.

**Using the host.** Rows start in order, longest predicted time first, whenever a CPU and the
predicted memory fit (the memory of a running row is the larger of the prediction and the peak its
progress file reports). If the first waiting row is held back by memory, a later row starts only if
it is predicted to end before the first could start, so the big rows are not starved; a row bigger
than the whole budget runs alone. Each row gets `--max-rss-mb` of 1.6 times its prediction (at
least 500 MB more), never above the budget. Scratch and `TMPDIR` are under `STATE`: keep `STATE`
on a disk with 1 GB free per running row, 5 GB or more with five-hour rows running.

### Memory and time model

Measured on Saga (shared, load average 6 to 9 while it ran, `taskset -c 0-3`, two rows at a time),
`batch_fit.py`, rows run at 300 s and 600 s with this branch's streaming runner. Peak MB of the row,
sum of its processes, and the tx + channel + rx wall seconds:

| Row | 300 s: MB, s | 600 s: MB, s |
|---|---|---|
| 110A-2400L-1fixed | 842, 267 | 1371, 527 |
| 110A-75L-2f-5ms-5hz | 777, 101 | 1235, 157 |
| 110A-4800Z-1fixed | 822, 284 | 1311, 742 |
| 110B-C-9600VL-awgn | 248, 20 | 394, 57 |
| 110B-C-3200VL-poor (fails: receiver loses sync) | 289, 7 | 485, 23 |
| 110B-C-9600VL-doppler-sweep (fails) | 264, 7 | 482, 16 |
| 110D-D-wid10L-awgn | 202, 34 | 310, 71 |
| 110D-D-wid10L-poor | 290, 37 | 485, 77 |
| 110D-D-wid13L-poor | 290, 25 | 485, 54 |

The raw figures, with per-stage times and CPU seconds, are in `batch-fit-data.json`. The fit is a
line `a + b x signal_s` per family, through the 300 s and 600 s points of the worst row, then
rounded up:

| Family | Peak MB | Wall s | Notes |
|---|---|---|---|
| serial | 300 + 1.75 s | 15 + 1.25 s | `m110a_rx` holds the signal: 6.6 GB at 3600 s; 95 percent of the time is `rx` |
| Appendix C | 100 + 0.65 s | 10 + 0.15 s | 11.8 GB at 18000 s (fading `m110d_chan`/`appc_rx`) |
| Appendix D | 90 + 0.65 s | 10 + 0.20 s | 11.8 GB at 18000 s |

Check against `cluster.md`: `appc` 3200VL awgn at 3603 s measured 1830 MB (fit: 2440 MB); that page's
estimate for five-hour rows (9 to 12 GB) agrees with 11.8 GB. The fit is extrapolated 6 to 60 times
past the data (no run over 600 s was made on Saga), so the guard and the 1.5 times retry stand
behind it; the wall figures are what the ETA starts from, and the ETA replaces them with measured
throughput after two minutes. The two Appendix C rows that failed ended early (the receiver lost the
signal), so the Appendix C and D wall figures are the passing rows' times rounded up by half. The
prediction for the whole batch is 66 lane-hours (serial 41, Appendix C 9, Appendix D 15); memory
(two 3600 s serial rows fill a 20 GB budget) sets the real pace, about a day on a 6-CPU, 23 GB host.

### Progress, status and the screen

`run_line.py --progress PATH` rewrites `PATH` atomically every 10 s, and at once when the stage
changes, with the stage (`tx`, `channel`, `rx`, `score`), seconds run, peak MB, and `bits_scored` of
`bits_total` from the streaming scorer. Only the scoring stage counts bits; before it the percentage
is the finished stages' shares plus the current stage's time against its prediction (capped at 98
percent of that stage), so a row that runs past its prediction waits at the end of its stage rather
than showing 100. `batch.py run` rewrites `status.json` every 2 s: rows done, failed (a failed row
is a result, not an error), gap, remaining, running, errors; signal seconds done of total;
per-running-row percent and ETA; the last eight attempts; the last submit. The overall ETA is the
remaining predicted lane-seconds divided by the lane-seconds finished per wall second since this
`run` began, measured once two minutes have passed.

`batch_status.py STATE` is the screen for a text console: 80 x 25 or larger, ANSI and box-drawing
characters only, no `curses`; `--ascii` swaps in `+-|#.`, `--once` prints one frame. It shows the
overall bar with percent and ETA (UTC), one bar per running row, counts, the last finished rows,
the modem commit and the last submit. A missing, partial or stale `status.json` shows a message.

### Submit the work and the proof

`batch_submit.py` (started by `run --submit-remote URL --submit-branch BRANCH`, or by
`batch.py submit`) runs after every finished row. It first runs `verify` and stops if a record does not
verify (exit 4, nothing pushed). It copies the records, `manifest.json` (record SHA-256s, binary
SHA-256s, modem and runner commits, host CPU model, kernel, Python, NumPy, SciPy, the model),
`SUMMARY.md`, `ledger.jsonl` and `SHA256SUMS` into a git checkout (`STATE/submit-checkout`, or
`--submit-checkout`), stages those paths by name, commits, and pushes `HEAD:refs/heads/BRANCH`: never a
`+` refspec, never another branch (`main` and `master` are refused). It starts from the remote's tip
if the remote has moved. Only `records/<row>__<class>__d1c1.json` and the four top-level files can be
committed: no audio, no logs. Offline or refused, the commit waits in the checkout and the next try
(30 s, doubling to 30 min, never blocking the rows) pushes it; the final try is when the batch ends.
`SUMMARY.md` has one line per table row (result, errors against the allowed count, a relative link to
its record), the gap rows with their reasons, the partial gaps, and the counts (plan section 7).
Check a submitted branch with `sha256sum -c SHA256SUMS`.

Tests: `python3 -I tests/test_conformance_batch.py` (state and resume, kill in the middle of a row,
drain, stop, packing, progress, verify, submit to a local bare repo, offline queue, the renderer; the
rows run through the real `run_line.py` and the modem programs of a build: `tests/modem_build.py` builds
them from the checkout into `build/modem-test`, or uses the `CONF_BUILD` build when its `BUILD_STAMP` names this
commit; a build that fails fails the run).

## Files

| File | Purpose |
|---|---|
| `run_line.py`, `run_table.py` | command lines |
| `batch.py`, `batch_lib.py`, `batch_status.py`, `batch_submit.py`, `progress_lib.py` | the durable batch, its screen and its submitter |
| `batch_fit.py`, `batch-fit-data.json` | the memory and time measurements behind the batch model |
| `runner_lib.py` | row plans, data, TX/channel/RX, error counting, records |
| `stream_rx.py` | the stream path: the station's live receivers, fed 48 kHz PCM |
| `cluster.md` | what a cluster node needs, how a row is handed to it, memory per tool |
| `gaps.json` | rows and bandwidths the repo cannot run, with the reason |
| `records/` | committed pre-check records and summaries |
| `tests/test_conformance_runner.py` | unit tests (`python3 -I tests/test_conformance_runner.py`) |
