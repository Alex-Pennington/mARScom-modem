# Running rows on the Raspberry Pi cluster (plan Step 4)

Step 4 runs 91 table rows at full length. One row is one `run_line.py` process with its own
scratch directory, so a node needs nothing from another node. This page says what a node needs, how
a row reaches it, and where the memory goes. The nodes are Raspberry Pi 4, aarch64 Linux, 1 GB of
RAM each.

## What a node needs

| Item | Detail |
|---|---|
| Checkout | the repo at the commit the run is to be recorded against; the record carries `git rev-parse HEAD` and a dirty flag, so a node with local edits records them. A node that runs from a bundle has no `.git` and no `git`: see "Running from a bundle" below |
| Python | 3.12 or later with NumPy 2.1 or later. No SciPy: the runner reads and writes WAV with the standard library, resamples with its own `resample_poly` and takes its FFTs from `numpy.fft`. Nothing else: the memory guard reads `/proc` itself, there is no `psutil`. NumPy before 2.0 runs but its FFT differs from the one the records were made with in the last bits, so the 96 kHz IQ the serial receiver is fed can differ in a few float32 values |
| Binaries | `modem_tx_wav`, `m110a_rx`, `m110d_tx`, `m110d_rx` in `<build>/bM/bin/`; `appc_tx`, `appc_rx` in `<build>/dsp/`; `m110d_chan` in `<build>/conformance/` |
| Build | on the node, `JOBS=1 sh build.sh build` (compiling `m110a_rx` and the library wants about 1 GB: do it once, on a node with swap, or cross-compile), or cross-compile on a host and copy the six binaries (below). `m110d_chan` is built from one file by the first run if it is missing, which needs `g++` |
| Disk | see below |
| CPU | one core per row: every tool is single-threaded and the runner sets the BLAS thread counts to 1 |

Cross-compile (checked 2026-12-20 with `g++-aarch64-linux-gnu` 13 on x86_64 Ubuntu 24.04; the six
binaries built and `m110a_rx` decoded a 2400L burst under `qemu-aarch64`):

    cat > aarch64.cmake <<'EOF'
    set(CMAKE_SYSTEM_NAME Linux)
    set(CMAKE_SYSTEM_PROCESSOR aarch64)
    set(CMAKE_C_COMPILER aarch64-linux-gnu-gcc)
    set(CMAKE_CXX_COMPILER aarch64-linux-gnu-g++)
    EOF
    cmake -S . -B out/dsp -DMODEM_AIR=ON -DCMAKE_BUILD_TYPE=Release -DCMAKE_TOOLCHAIN_FILE=$PWD/aarch64.cmake
    cmake --build out/dsp -j2 --target appc_tx appc_rx
    cmake -S third_party/m110-modem -B out/bM -DCMAKE_BUILD_TYPE=Release -DCMAKE_TOOLCHAIN_FILE=$PWD/aarch64.cmake
    cmake --build out/bM -j2 --target m110a_rx modem_tx_wav m110d_tx m110d_rx
    mkdir -p out/conformance
    aarch64-linux-gnu-g++ -O2 -std=c++17 -o out/conformance/m110d_chan third_party/m110-modem/m110d_chan/main.cpp

No tool the runner uses has x86-only code. The one SIMD header in the modem sources
(`src/dsp/mlse_advanced.h`, `<emmintrin.h>`/`<immintrin.h>`) is guarded by `__SSE2__`/`__AVX2__`
and no built tool includes it; `src/common/license.h` (`<cpuid.h>`) is likewise included by none.

**Results are not bit-identical across architectures.** On aarch64 GCC contracts multiply-adds by
default, so `modem_tx_wav` and `appc_tx` write audio that differs from the x86 audio in about 0.05
percent of samples, by 1 LSB (measured: 242 of 509,040 and 26 of 88,669 samples). A decode result
can in principle differ. Every record carries `host_type.machine`; run a whole Step 4 on one
architecture, or run a row on both and compare.

## Disk per row

All of it is under the row's `--work` directory (default `<scratch>/work/<row>.<pid>`), deleted when
the row ends. At the same time on disk, per second of signal: the TX audio (48 kHz for the 110A rows,
the simulator rate, 9600 Hz, for the others) 96 KB/s or 19.2 KB/s; the signal at 9600 Hz 19.2 KB/s; the
channel output 19.2 KB/s. A file is removed as soon as the next stage has read it.

| Row | Longest time on disk |
|---|---|
| 110A serial, 3600 s | TX audio 346 MB + signal 69 MB, then signal + channel output 138 MB, then 69 MB |
| Appendix C or D, 3600 s | about 140 MB |
| Appendix C, 18000 s (the 5 h Poor rows) | about 700 MB |

Allow 1 GB of free disk for a node. The records are a few kilobytes and go to `--out`.

## How one row is handed to a node

    python3 -I conformance/run_line.py ROW-ID --build BUILD --out OUT --work WORK \
        --max-rss-mb 600 [--data-seed N] [--chan-seed N]

with `CONF_SCRATCH` and `TMPDIR` on the node's disk (never `/tmp` on a shared host). The exit code is
the result: 0 pass, 1 fail, 2 run error (tool failure, simulator clipping, or the memory limit),
3 gap. The record `OUT/<row>__conformance__d<seed>c<seed>.json` is the one thing to copy back. A
node that exits 2 has no record: send the row to a larger host.

The row list is `R.load_rows()` minus the gaps (`run_table.py --list-gaps`). A dispatcher on the
head node needs only the row id, the two seeds and the commit. `run_table.py --max-rss-mb N`
passes the limit to every row, for a single host.

## Running from a bundle

A hash-pinned ZIP bundle, extracted (for example into `/dev/shm`) and run as
`/usr/bin/python3 -I conformance/run_line.py ...`. The bundle root is the directory that holds
`conformance/`. `-I` ignores `PYTHONPATH`, so the runner finds its own packages:

| Path under the bundle root | What |
|---|---|
| `conformance/run_line.py`, `runner_lib.py`, `progress_lib.py`, `tables/` | the runner and the table rows it reads (`tables/*.json`) |
| `pylib/` | optional. When this directory exists, `runner_lib.py` puts it first on `sys.path` before it imports NumPy, so a `pylib/numpy/` (and `pylib/numpy.libs/`) from a wheel unpacked there is the NumPy that runs. The path is `<bundle root>/pylib`, taken from the location of `runner_lib.py`; no environment variable is read. A git checkout has no `pylib/` and uses the system NumPy as before |
| `third_party/m110-modem/m110d_chan/main.cpp`, `third_party/m110-modem/src/channel/appe_channel.h` | read to name the simulator version in the record (the run reads them; it does not build them when `<build>/conformance/m110d_chan` exists) |
| the six binaries | wherever `--build` points (layout above) |

Unpack a NumPy wheel with `unzip` (or `pip install --target pylib numpy==2.1.3` on a host with the
same ABI) and delete `numpy/**/tests/` to save about 6 MiB. The record is the same for any NumPy
from 2.1 to 2.5 (measured on x86-64: component digests of the data stream, the resampler and the
FFT, and whole rows for 2.1.3). Do not bundle SciPy.

### The record's commit, with no git

`modem.commit` and `simulator.commit` are taken from the command line:

    python3 -I conformance/run_line.py ROW-ID ... --modem-commit <40 hex digits> --no-git-metadata

* `--modem-commit SHA` names the commit of the modem source in the bundle (a full lowercase id).
  There is no `MODEM_COMMIT` file: the workload passes the flag, so the commit sits in the task
  description beside the bundle hash it belongs to.
* `--no-git-metadata` makes no git call at all (no `rev-parse`, no `status`): the record's commit is
  the given SHA, or `""` when none is given, and `tree_dirty` is `false`. Use it on every node with
  no git installed.
* Without `--no-git-metadata` git is asked first. In a git checkout `--modem-commit` must equal
  `git rev-parse HEAD`, or the run stops with exit 2 before it starts any work; with a checkout that
  has no `.git`, or no `git` binary, the given SHA is used as is. A run with neither flag behaves as
  before.
* Not covered: the dev-only `--sim codec2` cross-check fetches codec2 with git and needs SciPy for its
  filter design; it is not a cluster path.

### Which digests depend on the CPU

Compare hosts, and records from different hosts, on `received_sha256`, `bit_errors`, `bits_sent`,
`alignment`, `data.sha256` and `result`. Those are what plan section 5 pins for a seed, commit and
setting. The digests below are weaker and are checked by `selfcheck.py`, not by comparing records.

| Digest | Depends on |
|---|---|
| PCG64 data stream (`data.sha256`) | nothing: integer arithmetic |
| Resampler output, hence the converted WAVs and the IQ stream | the filter design and the elementwise arithmetic. numpy's `sin` and `exp` are not the same on every CPU (AVX-512 hosts use SVML and AVX512F loops that round some results one ulp differently from AVX2, baseline and libm), and numpy's `sinc` and `i0` call them. The runner designs the filter with correctly rounded `sin` and `exp` (exact decimal arithmetic) and writes numpy's pairwise sum out, so it uses no numpy transcendental or reduction. Measured on x86-64 with `NPY_DISABLE_CPU_FEATURES` from none to AVX2, FMA3, AVX, F16C, SSE4.x and POPCNT all disabled: the same bits. Not measured on an AVX-512 host or on aarch64 (no such host here) |
| IQ stream (`m110a_rx` input) | the above, and numpy's FFT in the Hilbert step, which is **architecture-dependent**: numpy 2.1 to 2.5 on x86-64 gives one stream under every SIMD dispatch, but on aarch64 the FFT (compiled with fused multiply-add) rounds differently. Measured under qemu-aarch64 against x86-64 on the same 20 s piece: the resampled input to the FFT is bit-identical, about 99 percent of the FFT output values differ in the last bit or two (largest difference 3e-16 relative), and the float32 IQ stream differs in some values. The decoded bits do not: `received_sha256` and the error counts are the same on both (smoke row and a 60 s 2400L row under qemu). The complex rotation is written as separate real multiplies and adds so that no fused multiply-add enters it |
| TX audio from `modem_tx_wav` and `appc_tx` | the architecture: aarch64 contracts multiply-adds (above) |

A host whose `selfcheck.py` prints FAIL for the resampler or the IQ stream does not reproduce the
x86-64 audio; its records are still valid conformance records of that host (the receiver sees what
that host made), but name the host class when comparing them.

### Checking a board

    python3 -I conformance/selfcheck.py

No arguments; it reads nothing, writes nothing (not even bytecode) and starts no process. It
prints `PASS`/`FAIL` for the PCG64 stream, the eight resampler ratios the runner uses (5/1, 1/5, 5/6,
6/5, 1/6, 12/1, 2/1, 10/1) and the serial IQ stream (three pieces; about 2 s on x86-64) against the digest stored for the machine's architecture (`x86_64` or `aarch64`; any other architecture fails with "no stored digest"), then
`selfcheck OK|FAILED numpy=... machine=... python=... simd=...` and exits 0 or 1. The stored
digests were made with scipy 1.11 on x86-64. The `aarch64` IQ digest was derived under qemu-aarch64 (Debian python 3.13.5, numpy 2.1.3 cp313) and is to be confirmed on a physical board by the cluster's first receipt; if a board prints a different value, the board's value replaces it. Run it on each board once per bundle; the `simd=` field
says which numpy dispatch ran.

## The memory guard

`--max-rss-mb N` samples the resident memory of the runner and everything it has started (the sum
over the process tree, from `/proc`, every 50 ms) and keeps the peak, in total and per stage
(`tx`, `channel`, `rx`, `score`). Above N it kills the tools and stops the row with exit 2, a run
error, so a node never swaps its way to a result and a memory failure is never read as a BER failure.
The peak is recorded in every record as `run_time.memory` and printed as `peak_rss_mb=`. The
sample is floored by the kernel's `ru_maxrss` for the runner and its largest child.

## Memory: what is bounded and what is not

The runner holds no signal in memory: data, audio and IQ are made, written, read, hashed and
scored in pieces (the data in 64 KiB pieces, regenerated for scoring; the audio in 20 s pieces with a
1 s pad, the same pieces the earlier whole-array runner used, so the samples are the same). The
96 kHz IQ goes to `m110a_rx` through a pipe, not a file. The runner's own peak is the NumPy
import (30 MB on x86-64 with NumPy 2.1; 80 MB when SciPy was imported too) plus, on the 110A rows, one 22 s piece of the front end (about 190 MB above that),
and does not grow with the row.

The modem tools are a different matter and are unchanged: each reads or builds the whole signal.
Measured peak resident size of each tool, short run and 10 times longer, same rows:

| Tool | Row | 68 s | 610 s | one hour (extrapolated in proportion) |
|---|---|---|---|---|
| `modem_tx_wav` | 110A 2400L | 64 MB | 438 MB | 2.6 GB |
| `appc_tx` | 110B 9600VL | 14 MB | 112 MB | 0.7 GB |
| `m110d_tx` | 110D WID 10 | 22 MB | 163 MB | 1.0 GB |
| `m110d_chan` | AWGN | 17 MB | 137 MB | 0.8 GB |
| `m110d_chan` | two-path fading | 50 MB | 402 MB | 2.4 GB |
| `appc_rx` | 110B 9600VL | 36 MB | 309 MB | 1.8 GB |
| `m110d_rx` | 110D WID 10 | 30 MB | 228 MB | 1.4 GB |
| `m110a_rx` | 110A 2400L | 197 MB | 1124 MB | 6.7 GB |

Whole rows, peak of the row (runner and tools together) from `run_time.memory`, runner unchanged
in memory use between lengths (its own Python: 88 MB at 60 s, 97 MB at 600 s, 96 MB at 3600 s):

| Row | Length | Peak of the row | Stage that sets it |
|---|---|---|---|
| 110B-C-9600VL-awgn | 605 s | 390 MB | `appc_rx` |
| 110D-D-wid10L-awgn | 612 s | 311 MB | `m110d_rx` |
| 110A-2400L-1fixed | 611 s | 1368 MB | `m110a_rx` |
| 110B-C-3200VL-awgn | 3603 s | 1830 MB | `appc_rx` (`appc_tx` 704 MB, `m110d_chan` 876 MB) |

The 110A rows at 3600 s and the 5 h Poor row were not run: their tools need about 7 GB and 12 GB.

Every tool grows in step with the signal, so **a one-hour row does not fit 1 GB, and a five-hour row
needs about 9 GB (`appc_rx`) to 12 GB (`m110d_chan` with fading)**, with any runner. The tools are unchanged because none of them can be made to
stream without changing what it computes:

- `m110a_rx` keeps the whole message window as float audio (48 kHz, 4 bytes: 691 MB for an hour)
  and hands it to `ModemRX::decode`, which copies it and measures the soft-demapper SNR over every
  probe in the buffer. The window alone is more than 600 MB. `ModemRX` has a streaming decode, but
  its result differs from `decode()` (docs/m110a-streaming-rx.md: 42 of 180 fading cases differ).
- `m110d_chan` makes the analytic signal with one FFT over the whole signal and builds the fading
  gains over its whole length; only the AWGN rows (no paths, no shift) could stream, in two passes
  (the noise generator is sequential, the peak gain needs a first pass).
- `appc_rx`, `m110d_rx` and the three transmitters build and hold whole-signal vectors.
