# Conformance runner (plan Step 3)

Plan: greybeard-ale-public#77, section 4 Step 3. Tracking issue: mARScom-modem#2. The runner
takes a row of the performance tables (`tables/`), sends known data through our transmitter, a
channel simulator and our receiver, counts bit errors and writes the section 5 record. It uses
the repo's TX and RX tools as they are and changes no modem source. No MIL-STD clause governs
the runner layout; the pass lines come from the tables, which cite their sections.

Python 3.12, NumPy and SciPy. Build the modem once (the runner builds the simulator itself,
into `<build>/conformance/`):

    JOBS=4 sh build.sh build          # or any directory; pass it with --build or CONF_BUILD

## Run one line

    python3 -I conformance/run_line.py 110B-600L-2f-2ms-1hz \
        [--seconds S | --bits N] [--data-seed N] [--chan-seed N] \
        [--sim m110d_chan|codec2] [--precheck zero|known-bad] [--out DIR]

With no override it runs the row's full duration or bit count (`min_duration_s`, `min_bits`;
3600 s where the standard states none, as `tables/README.md` explains). The record goes to
`--out` (default `conformance/runs/`, not committed). Exit codes: **0 pass, 1 fail, 2 run
error** (tool failure, simulator clipping, bad argument), **3 gap** (no TX/RX path for the row,
or the simulator cannot make its channel).

A run with `--seconds` or `--bits` is a short run: the record says `"conformance": false` and
carries the override. Its pass line is `floor(max_ber x bits sent)`, so a short run proves nothing
about the row.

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

## Files

| File | Purpose |
|---|---|
| `run_line.py`, `run_table.py` | command lines |
| `runner_lib.py` | row plans, data, TX/channel/RX, error counting, records |
| `gaps.json` | rows and bandwidths the repo cannot run, with the reason |
| `records/` | committed pre-check records and summaries |
| `tests/test_conformance_runner.py` | unit tests (`python3 -I tests/test_conformance_runner.py`) |
