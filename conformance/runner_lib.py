# SPDX-License-Identifier: GPL-3.0-or-later
"""Conformance runner library (plan Step 3, mARScom-modem#2; plan text greybeard-ale-public#77).

One table row, end to end: known data -> our transmitter -> channel simulator -> our receiver ->
bit errors against the known data -> record (plan section 5). Test tooling only: nothing here is
linked into the modem and no modem source is changed.

Exit codes of a run (EXIT_*): 0 pass, 1 fail (BER above the pass line, or sync lost), 2 run error
(tool failure, simulator clipped, bad arguments), 3 gap (the repo has no TX/RX path for the row,
or the chosen simulator cannot make the row's channel).
"""
import datetime
import hashlib
import json
import math
import os
import platform
import re
import resource
import shutil
import signal
import subprocess
import sys
import threading
import time
import wave
from decimal import Decimal, localcontext
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]


def add_bundled_pylib(root=None):
    """Put `<bundle root>/pylib` first on sys.path when that directory exists, so a bundle carries
    its own numpy under `python3 -I` (which ignores PYTHONPATH). The path comes from this file's own
    location, never from the environment. A git checkout has no such directory and is unchanged.
    Returns the directory added, or None."""
    d = Path(root or REPO) / "pylib"
    if d.is_dir() and str(d) not in sys.path:
        sys.path.insert(0, str(d))
        return d
    return None


add_bundled_pylib()
for _n in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_n] = "1"
import numpy as np

from progress_lib import Progress

EXIT_PASS, EXIT_FAIL, EXIT_ERROR, EXIT_GAP = 0, 1, 2, 3
SCHEMA = "mARScom-conformance-record/1"
TABLES = REPO / "conformance" / "tables"
RX_PATHS = ("file", "stream")        # file: the file decoders; stream: the station's live receivers (stream_rx.py)
STREAM_SUFFIX = "__stream"           # the name of a stream record: the file record's name plus this
SIM_FS = {"m110d_chan": 9600, "codec2": 8000}   # 9600: 110D E.5.1; 8000: codec2 ch is checked at 8 kHz
CODEC2_COMMIT = "e39d3f90b64ab2273fc292034e23a773ad026355"
CODEC2_URL = "https://github.com/drowe67/codec2"
CODEC2_SNR_CORRECTION_DB = 3.01      # simulator/REPORT.md: ch measures 3.02 dB below the set SNR
DEFAULT_SERIAL_S = 3600              # rows with no stated duration (110A and 110D serial): README, Step 1
ZERO_SECONDS = 30
BAD_OFFSETS_DB = (10, 20, 30)        # known-bad: SNR steps below the row's, tried in order until the row fails
BAD_FLOOR_DB = -10                   # sync rows and rows at 40 dB or more (static multipath, 50 dB): first step's SNR
SYNC_SNR_NOTE = "pass line for sync rows: message acquired, EOM found, every sent bit delivered"
# 110D Table D-XLIX (3 kHz) user data rate of each WID, bit/s: third_party/m110-modem/src/m110d/appd_tables.h
WID_RATE_3K = [75, 150, 300, 600, 1200, 1600, 3200, 4800, 6400, 8000, 9600, 12000, 16000, 2400]


class RunError(Exception):
    """The run could not be completed: it is not a conformance result (exit 2)."""


class Gap(Exception):
    """No TX/RX path (or no channel) for this row (exit 3)."""


# ---------------------------------------------------------------- tables and plan

def load_rows():
    rows = {}
    for ed in ("110A", "110B", "110D"):
        for r in json.loads((TABLES / f"{ed}.json").read_text())["rows"]:
            rows[r["id"]] = r
    return rows


def pass_line_errors(max_ber, bits):
    """Largest error count that still meets max_ber: floor(max_ber x bits), in exact decimal."""
    if max_ber is None:
        return None
    return int((Decimal(repr(float(max_ber))) * Decimal(int(bits))).to_integral_value(rounding="ROUND_FLOOR"))


def row_family(row):
    """'serial' (110A Table XX family), 'appc', 'appd' or 'appf'."""
    rid = row["id"]
    if "-C-" in rid:
        return "appc"
    if "-D-" in rid:
        return "appd"
    if "-F-" in rid:
        return "appf"
    return "serial"


def row_rate(row):
    if row["rate_bps"]:
        return row["rate_bps"]
    wid = (row.get("waveform") or {}).get("wid")
    return WID_RATE_3K[wid] if wid is not None else None


def row_bandwidth_khz(row):
    m = re.search(r"-static-(\d+)k-", row["id"])
    return int(m.group(1)) if m else 3


def plan_row(row):
    """Decide the TX/RX pair for a row. Returns a dict, or raises Gap with the reason."""
    fam = row_family(row)
    rate = row_rate(row)
    plan = {"family": fam, "rate_bps": rate, "bandwidth_khz": 3, "partial_gaps": []}
    if fam == "appf":
        raise Gap("Appendix F 2-ISB: the repo has no two-sideband transmitter or receiver "
                  "(no 2-ISB code under src/, tools/ or third_party/)")
    if fam == "serial":
        il = {"none": "S", "long": "L"}[row["interleaver"]]
        plan["mode"] = f"{rate}{il}"
        plan["tx"], plan["rx"] = "modem_tx_wav", "m110a_rx"
    elif fam == "appc":
        if rate == 12800:
            raise Gap("Appendix C 12800 bps has only the ultra-short setting in third_party/m110b-appc "
                      "(src/tables.cpp: 12800 is allowed with US only); the row needs the very-long interleaver")
        plan["mode"] = f"{rate}VL"
        plan["tx"], plan["rx"] = "appc_tx", "appc_rx"
    else:
        bw = row_bandwidth_khz(row)
        wf = row.get("waveform") or {}
        if 3 not in wf.get("bandwidths_khz", [3]) or bw != 3:
            raise Gap(f"Appendix D {bw} kHz: m110d_tx and m110d_rx are 3 kHz only (src/m110d/appd_tx.h)")
        plan["wid"] = wf["wid"]
        plan["mode"] = f"WID{wf['wid']}L"
        plan["tx"], plan["rx"] = "m110d_tx", "m110d_rx"
        plan["partial_gaps"] = [f"{b} kHz: m110d_tx and m110d_rx are 3 kHz only"
                                for b in wf.get("bandwidths_khz", []) if b != 3]
    return plan


def default_duration_s(row):
    """Row duration, or the 3600 s plan default where the standard states none."""
    return row["min_duration_s"] if row["min_duration_s"] else DEFAULT_SERIAL_S


# ---------------------------------------------------------------- data and alignment

def _prbs_period():
    state, period = 0x7FF, []
    for _ in range(2047):
        period.append((state >> 10) & 1)
        fb = ((state >> 10) ^ (state >> 8)) & 1
        state = ((state << 1) | fb) & 0x7FF
    return np.array(period, dtype=np.uint8)


def prbs2047_bits(nbits, phase=0):
    """Test pattern 2047: ITU-T O.153 2^11-1 sequence, x^11 + x^9 + 1, register seeded all ones,
    output taken from stage 11. `phase` starts the stream that many bits into the period."""
    idx = (np.arange(nbits, dtype=np.int64) + phase) % 2047
    return _prbs_period()[idx]


PATTERN_PRBS, PATTERN_PRNG = "jitc-2047 (O.153 2^11-1)", "prng-pcg64"
DATA_CHUNK = 1 << 16     # bytes per piece of the data stream; a multiple of 8, as the PCG64 stream needs


def pattern_name(row):
    return PATTERN_PRBS if row.get("test_pattern") else PATTERN_PRNG


def data_chunks(row, nbits, seed, chunk=DATA_CHUNK):
    """The row's known data as pieces of at most `chunk` bytes, in order. Joined they are exactly
    what make_data returns, so nothing holds the whole stream: the receiver's output is scored
    against a regenerated copy. nbits must be a positive multiple of 8; bits go out MSB first."""
    if nbits % 8 or nbits <= 0:
        raise RunError(f"bit count {nbits} is not a positive multiple of 8")
    total = nbits // 8
    if row.get("test_pattern"):
        per, phase = _prbs_period(), seed % 2047
        for pos in range(0, total, chunk):
            nb = min(chunk, total - pos)
            idx = (np.arange(nb * 8, dtype=np.int64) + pos * 8 + phase) % 2047
            yield np.packbits(per[idx]).tobytes()
    else:
        g = np.random.Generator(np.random.PCG64(seed))
        for pos in range(0, total, chunk):
            yield g.bytes(min(chunk, total - pos))


def make_data(row, nbits, seed):
    """(bytes, pattern name): the whole stream in memory. Short streams and tests only; a run
    uses data_chunks."""
    return b"".join(data_chunks(row, nbits, seed)), pattern_name(row)


_POP = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint8)


def count_errors(sent, got):
    """Bit errors of `got` against `sent`, aligned positionally from the first delivered bit.

    The receivers hand over the message from its start to its end-of-message, so the first
    delivered bit is the first sent bit. Alignment is positional and nothing is slid to flatter
    the count: a lost or inserted bit shifts everything after it and the errors say so. Bits the
    receiver did not deliver (got shorter) count as errors; bits delivered beyond the sent length
    also count as errors. A diagnostic search of +/-64 bit offsets runs only when more than 25
    percent of the bits are wrong, and only labels the failure (a slip) - it never changes the count.
    Returns a dict: bit_errors, bits_sent, delivered_bits, missing_bits, extra_bits, slip_hint.
    """
    n = len(sent)
    m = min(n, len(got))
    a = np.frombuffer(sent, dtype=np.uint8)[:m]
    b = np.frombuffer(got, dtype=np.uint8)[:m]
    wrong = int(_POP[a ^ b].sum()) if m else 0
    return _error_result(n, len(got), wrong, sent[:4096], got[:4096 + 16])


def count_errors_stream(sent_chunks, got_path, progress=None):
    """count_errors with the sent data as an iterable of byte pieces and the delivered data as a
    file: the same result dict, read in pieces of DATA_CHUNK bytes. `progress(bits)` is called
    after each piece with the bits compared so far."""
    got_n = Path(got_path).stat().st_size
    wrong, n, head_s = 0, 0, b""
    with open(got_path, "rb") as f:
        for piece in sent_chunks:
            n += len(piece)
            if len(head_s) < 4096:
                head_s += piece[:4096 - len(head_s)]
            g = f.read(len(piece))
            m = min(len(piece), len(g))
            if m:
                a = np.frombuffer(piece, dtype=np.uint8)[:m]
                b = np.frombuffer(g, dtype=np.uint8)[:m]
                wrong += int(_POP[a ^ b].sum())
            if progress:
                progress(n * 8)
        head_g = b""
        f.seek(0)
        head_g = f.read(4096 + 16)
    return _error_result(n, got_n, wrong, head_s, head_g)


def _error_result(n, got_len, wrong, head_sent, head_got):
    m = min(n, got_len)
    missing = (n - m) * 8
    extra = (got_len - m) * 8
    res = {"bits_sent": n * 8, "delivered_bits": got_len * 8, "compared_bits": m * 8,
           "missing_bits": missing, "extra_bits": extra,
           "bit_errors": wrong + missing + extra, "slip_hint": None,
           "method": "positional from the first delivered bit; missing and extra bits count as errors"}
    if n and res["bit_errors"] > 0.25 * n * 8 and m:
        sb = np.unpackbits(np.frombuffer(head_sent[:4096], dtype=np.uint8))
        gb = np.unpackbits(np.frombuffer(head_got[:4096 + 16], dtype=np.uint8))
        best = None
        for off in range(-64, 65):
            x = sb[max(0, -off):4096 - max(0, off)] if len(sb) >= 4096 else sb
            lo, hi = max(0, off), max(0, off) + len(x)
            y = gb[lo:hi]
            k = min(len(x), len(y))
            if k > 512:
                e = int((x[:k] != y[:k]).sum()) / k
                if best is None or e < best[1]:
                    best = (off, e)
        if best and best[1] < 0.05:
            res["slip_hint"] = {"offset_bits": best[0], "ber_at_offset": round(best[1], 4)}
    return res


# ---------------------------------------------------------------- signal helpers

def read_wav(path):
    """(rate, int16 samples) of a mono 16-bit PCM WAV, read whole (stdlib wave)."""
    try:
        with wave.open(str(path), "rb") as w:
            if w.getnchannels() != 1 or w.getsampwidth() != 2:
                raise RunError(f"{path}: expected mono 16-bit PCM")
            fs, raw = w.getframerate(), w.readframes(w.getnframes())
    except (wave.Error, EOFError) as e:
        raise RunError(f"{path}: not a PCM WAV file ({e})")
    return fs, np.frombuffer(raw, dtype="<i2").astype(np.int16)


# Dispatch-independent numerics. numpy picks its SIMD code at run time (NPY_DISABLE_CPU_FEATURES
# lists the choices), and on AVX-512 CPUs np.sin and np.exp (SVML / AVX512F loops) round some
# results one unit in the last place differently from the AVX2 and baseline loops and from libm. A
# filter tap that moves by one ulp changes resampled samples and, through them, the audio and IQ
# bytes. So the filter design below uses no numpy transcendental function and no numpy reduction:
# sin and exp are correctly rounded (exact decimal arithmetic, identical on every CPU, libm and
# numpy build), and the one sum is numpy's pairwise algorithm written out.

_PI = Decimal("3.14159265358979323846264338327950288419716939937510582097494459230781640628620899")


def _cr_sincos(y):
    """(sin y, cos y) of a float, each correctly rounded to float64."""
    with localcontext() as c:
        c.prec = 80
        x = Decimal(y)
        twopi = 2 * _PI
        x -= (x / twopi).to_integral_value() * twopi
        sin = term = x
        cos, k, limit = Decimal(1), 0, Decimal(10) ** -78
        t = Decimal(1)
        x2 = x * x
        n = 0
        while True:
            n += 1
            t = -t * x2 / ((2 * n - 1) * (2 * n))
            term = -term * x2 / ((2 * n) * (2 * n + 1))
            cos += t
            sin += term
            if abs(t) < limit and abs(term) < limit:
                break
        return float(sin), float(cos)


def _cr_exp(x):
    with localcontext() as c:
        c.prec = 80
        return float(Decimal(x).exp())


# numpy.i0's Chebyshev coefficients for |x| <= 8 (numpy/lib/_function_base_impl.py, _i0A)
_I0A = (-4.4153416464793395e-18, 3.3307945188222384e-17, -2.431279846547955e-16, 1.715391285555133e-15,
        -1.1685332877993451e-14, 7.676185498604936e-14, -4.856446783111929e-13, 2.95505266312964e-12,
        -1.726826291441556e-11, 9.675809035373237e-11, -5.189795601635263e-10, 2.6598237246823866e-09,
        -1.300025009986248e-08, 6.046995022541919e-08, -2.670793853940612e-07, 1.1173875391201037e-06,
        -4.4167383584587505e-06, 1.6448448070728896e-05, -5.754195010082104e-05, 0.00018850288509584165,
        -0.0005763755745385824, 0.0016394756169413357, -0.004324309995050576, 0.010546460394594998,
        -0.02373741480589947, 0.04930528423967071, -0.09490109704804764, 0.17162090152220877,
        -0.3046826723431984, 0.6767952744094761)


def _i0_small(x):
    """numpy.i0 for 0 <= x <= 8, with a correctly rounded exp."""
    y = x / 2.0 - 2
    b0, b1, b2 = _I0A[0], 0.0, 0.0
    for v in _I0A[1:]:
        b2, b1 = b1, b0
        b0 = y * b1 - b2 + v
    return _cr_exp(x) * (0.5 * (b0 - b2))


def _pairwise(a, lo, n):
    """numpy's pairwise summation of a[lo:lo+n] (DOUBLE_pairwise_sum), term for term."""
    if n < 8:
        res = 0.0
        for i in range(lo, lo + n):
            res += a[i]
        return res
    if n <= 128:
        r = a[lo:lo + 8]
        i = 8
        while i < n - (n % 8):
            for j in range(8):
                r[j] += a[lo + i + j]
            i += 8
        res = ((r[0] + r[1]) + (r[2] + r[3])) + ((r[4] + r[5]) + (r[6] + r[7]))
        while i < n:
            res += a[lo + i]
            i += 1
        return res
    n2 = n // 2
    n2 -= n2 % 8
    return _pairwise(a, lo, n2) + _pairwise(a, lo + n2, n - n2)


def _np_sum(a):
    """numpy.sum of a float64 list."""
    return _pairwise(a, 0, len(a))


_FILTERS = {}


def _resample_filter(up, down):
    """(half_len, taps): scipy.signal.resample_poly's default filter, firwin(2 * half_len + 1,
    1 / max(up, down), window=('kaiser', 5.0)) * up, computed one tap at a time in Python floats."""
    if (up, down) in _FILTERS:
        return _FILTERS[up, down]
    max_rate = max(up, down)
    half_len = 10 * max_rate
    numtaps = 2 * half_len + 1
    f_c = 1.0 / max_rate
    alpha = 0.5 * (numtaps - 1)
    beta_i0 = _i0_small(5.0)
    pi = float(np.pi)
    h = []
    for k in range(numtaps):
        m = k - alpha
        arg = pi * (f_c * m) if f_c * m != 0 else pi * 1.0e-20             # numpy.sinc
        sinc = _cr_sincos(arg)[0] / arg
        w = _i0_small(5.0 * math.sqrt(1 - ((k - alpha) / alpha) * ((k - alpha) / alpha))) / beta_i0
        h.append(f_c * sinc * w)
    s = _np_sum(h)                                                         # cos(0) == 1: the DC gain
    out = np.array([v / s * up for v in h])
    _FILTERS[up, down] = half_len, out
    return half_len, out


def resample_poly(x, up, down):
    """scipy.signal.resample_poly(x, up, down) for a 1-D real signal, same values to the bit."""
    g = math.gcd(int(up), int(down))
    up, down = int(up) // g, int(down) // g
    x = np.asarray(x, dtype=np.float64)
    if up == down == 1:
        return x.copy()
    n_in = len(x)
    n_out = n_in * up // down + bool(n_in * up % down)
    half_len, h = _resample_filter(up, down)
    n_pre_pad = down - half_len % down
    n_pre_remove = (half_len + n_pre_pad) // down
    hp = np.concatenate((np.zeros(n_pre_pad), h))
    per_phase = -(-len(hp) // up)
    hp = np.concatenate((hp, np.zeros(per_phase * up - len(hp))))
    y = np.zeros(n_out)
    if n_out == 0:
        return y
    m_lo, m_hi = n_pre_remove, n_pre_remove + n_out
    padl = per_phase - 1
    xz = np.concatenate((np.zeros(padl), x, np.zeros(max(0, ((m_hi - 1) * down) // up + 1 - n_in))))
    for r in range(up):                       # output samples m = r mod up share one filter phase
        m0 = m_lo + ((r - m_lo) % up)
        if m0 >= m_hi:
            continue
        k = len(range(m0, m_hi, up))
        phase, xi0 = (m0 * down) % up, (m0 * down) // up
        acc = np.zeros(k)
        for j in range(per_phase - 1, -1, -1):
            s = xi0 - j + padl
            acc += xz[s:s + down * (k - 1) + 1:down] * hp[phase + j * up]
        y[m0 - m_lo::up] = acc
    return y


def _product(a, b):
    # Keep the real multiplies separate from the adds, even on FMA hosts.
    z = np.empty(np.broadcast_shapes(a.shape, b.shape), np.complex128)
    z.real = a.real * b.real - a.imag * b.imag
    z.imag = a.real * b.imag + a.imag * b.real
    return z


def _roots(n, sign):
    # At most log2(n) portable sin/cos evaluations and multiplications per root.
    w = np.empty(n, np.complex128)
    w[0] = 1
    k = 1
    while k < n:
        s, c = _cr_sincos(sign * 2 * math.pi * k / n)
        w[k:2*k] = _product(w[:min(k, n-k)], np.complex128(complex(c, s)))
        k *= 2
    return w


def _chirp_rows(a, sign):
    """Bluestein for the remaining awkward factor. Pad the convolution only,
    never the Hilbert window. The nested transforms are powers of two."""
    n = a.shape[1]
    size = 1 << (2*n - 2).bit_length()
    chirp = _roots(2*n, sign)[np.arange(n, dtype=np.int64)**2 % (2*n)]
    kernel = np.zeros(size, np.complex128)
    kernel[:n] = chirp.conj()
    kernel[1-n:] = kernel[1:n][::-1]
    spectrum = _transform(kernel, -1)
    batch = max(1, (1 << 18) // size)
    for start in range(0, len(a), batch):
        rows = a[start:start+batch]
        buf = np.zeros((len(rows), size), np.complex128)
        buf[:, :n] = _product(rows, chirp)
        conv = _transform(_product(_transform(buf, -1), spectrum), 1)
        rows[:] = _product(conv[:, :n], chirp) * (1.0 / size)


def _transform(x, sign):
    """Unnormalized mixed-radix DFT on the last axis, with fixed operation
    order across CPUs. NumPy's precompiled FFT varies with the host ISA."""
    n = left = x.shape[-1]
    if not n:
        raise ValueError("empty transform")
    factors = []
    for r in (2, 3, 5, 7, 11, 13):
        while left % r == 0:
            factors.append(r)
            left //= r
    # Reverse mixed-radix digits while keeping independent batches separate.
    view = x.reshape([-1, left] + factors[::-1])
    a = view.transpose(0, *range(view.ndim-1, 0, -1)).astype(
        np.complex128, order="C", copy=True).reshape(-1, left)
    if left > 1:
        _chirp_rows(a, sign)
    w = _roots(n, sign)
    m = left
    for r in reversed(factors):
        a = a.reshape(-1, r, m)
        y = np.empty_like(a)
        stride = n // (r*m)
        if r == 2:
            v = _product(a[:, 1], w[:n//2:stride])
            np.add(a[:, 0], v, out=y[:, 0])
            np.subtract(a[:, 0], v, out=y[:, 1])
            del v
        else:
            for j in range(r):
                y[:, j] = a[:, 0]
                bins = (j*m + np.arange(m, dtype=np.int64)) * stride
                for k in range(1, r):
                    y[:, j] += _product(a[:, k], w[(k*bins) % n])
        a = y
        m *= r
    return a.reshape(x.shape)


def _fft_full(x):
    return _transform(x, -1)


def _i16(x):
    return np.clip(np.rint(x), -32768, 32767).astype("<i2")


def _chunked(x, fn, ratio, chunk_s=20, fs=48000, pad_s=1):
    """Run fn(segment) -> segment*ratio on overlapping chunks and trim the overlap, so a one-hour
    signal never sits in memory as float64. Edge effects fall inside the pad."""
    n, c, p = len(x), int(chunk_s * fs), int(pad_s * fs)
    outs = []
    for s in range(0, n, c):
        lo, hi = max(0, s - p), min(n, s + c + p)
        y = fn(x[lo:hi].astype(np.float64))
        a = int(round((s - lo) * ratio))
        outs.append(y[a:a + int(round(min(c, n - s) * ratio))])
    return np.concatenate(outs) if outs else np.zeros(0)


def resample_i16(x, fs_in, fs_out):
    if fs_in == fs_out:
        return x
    from math import gcd
    g = gcd(fs_in, fs_out)
    up, down = fs_out // g, fs_in // g
    y = _chunked(x, lambda s: resample_poly(s, up, down), up / down, fs=fs_in)
    return _i16(y)


IQ_RATE, IQ_OFFSET_HZ = 96000, 10000     # the same front-end settings tools/air.py uses for m110a_rx
BLOCK_S = 20                             # seconds of audio per piece: fixes the edge effects, so never change it
SUB = 1 << 18                            # samples per slice of the elementwise steps (memory only)


class Wav:
    """A mono 16-bit PCM WAV read in pieces: the signal never sits in memory."""

    def __init__(self, path):
        self.path = Path(path)
        size = self.path.stat().st_size
        with open(path, "rb") as f:
            h = f.read(12)
            if len(h) < 12 or h[:4] != b"RIFF" or h[8:12] != b"WAVE":
                raise RunError(f"{path}: not a RIFF/WAVE file")
            fmt = None
            while True:
                ck = f.read(8)
                if len(ck) < 8:
                    raise RunError(f"{path}: no data chunk")
                cid, csz = ck[:4], int.from_bytes(ck[4:], "little")
                if cid == b"fmt ":
                    b = f.read(csz + (csz & 1))
                    fmt = (int.from_bytes(b[0:2], "little"), int.from_bytes(b[2:4], "little"),
                           int.from_bytes(b[4:8], "little"), int.from_bytes(b[14:16], "little"))
                elif cid == b"data":
                    self.offset = f.tell()
                    csz = min(csz, size - self.offset)
                    break
                else:
                    f.seek(csz + (csz & 1), 1)
        if fmt is None or fmt[0] != 1 or fmt[1] != 1 or fmt[3] != 16:
            raise RunError(f"{path}: expected mono 16-bit PCM")
        self.fs, self.n = fmt[2], csz // 2

    def read(self, lo, hi):
        """Samples lo..hi as int16."""
        hi = min(hi, self.n)
        with open(self.path, "rb") as f:
            f.seek(self.offset + 2 * lo)
            x = np.fromfile(f, dtype="<i2", count=max(0, hi - lo))
        return x


class WavWriter:
    """Canonical 44-byte-header mono 16-bit PCM WAV, appended to in pieces."""

    def __init__(self, path, fs):
        self.f, self.fs, self.n = open(path, "wb"), fs, 0
        self.f.write(b"\0" * 44)

    def write(self, x):
        self.f.write(np.ascontiguousarray(x, dtype="<i2").tobytes())
        self.n += len(x)

    def close(self):
        d = self.n * 2
        self.f.seek(0)
        self.f.write(b"RIFF" + (36 + d).to_bytes(4, "little") + b"WAVEfmt " + (16).to_bytes(4, "little") +
                     (1).to_bytes(2, "little") + (1).to_bytes(2, "little") + self.fs.to_bytes(4, "little") +
                     (self.fs * 2).to_bytes(4, "little") + (2).to_bytes(2, "little") + (16).to_bytes(2, "little") +
                     b"data" + d.to_bytes(4, "little"))
        self.f.close()


def convert_wav(src, dst, fs_out, remove_src=False):
    """src WAV -> canonical dst WAV at fs_out, in pieces of BLOCK_S seconds with a 1 s pad (the
    same geometry and arithmetic as resample_i16, so the samples are the same)."""
    w = Wav(src)
    out = WavWriter(dst, fs_out)
    try:
        if w.fs == fs_out:
            for s in range(0, w.n, 1 << 20):
                out.write(w.read(s, s + (1 << 20)))
        else:
            from math import gcd
            g = gcd(w.fs, fs_out)
            up, down = fs_out // g, w.fs // g
            n, c, p = w.n, BLOCK_S * w.fs, w.fs
            ratio = up / down
            for s in range(0, n, c):
                lo, hi = max(0, s - p), min(n, s + c + p)
                y = resample_poly(w.read(lo, hi).astype(np.float64), up, down)
                a = int(round((s - lo) * ratio))
                out.write(_i16(y[a:a + int(round(min(c, n - s) * ratio))]))
    finally:
        out.close()
    n = w.n if w.fs == fs_out else out.n
    if remove_src:
        Path(src).unlink()
    return n


def _cyc48():
    """The 48-entry rotation table exp(j 2 pi (5 k mod 48) / 48), complex128, as numpy.exp gave it
    where numpy's sin and cos are libm's, but correctly rounded and so the same on every CPU. The
    angle is taken the way numpy evaluated `2j * pi * k / 48`: (2 pi k) times the reciprocal of 48."""
    out = np.empty(48, dtype=np.complex128)
    for k in range(48):
        sin, cos = _cr_sincos((2.0 * math.pi * float(k * 5 % 48)) * (1 / 48))
        out[k] = complex(cos, sin)
    return out


def iq_blocks(path):
    """The 96 kHz complex64 IQ the receiver is fed, as pieces of bytes: the audio WAV carried
    10 kHz up, the form tools/air.py feeds m110a_rx (analytic signal, then a 10 kHz shift;
    `--offset 10000 --dial 0`). Pieces of BLOCK_S seconds of audio with a 1 s pad, as before."""
    return iq_pieces(Wav(path))


def iq_pieces(w):
    """iq_blocks for any source with .fs, .n and .read(lo, hi) (int16 samples), such as Wav."""
    fs = w.fs
    if IQ_RATE % fs:
        raise RunError(f"cannot form {IQ_RATE} Hz IQ from {fs} Hz")
    up = IQ_RATE // fs
    cyc = _cyc48()                                               # exp(j 2 pi 10000 n / 96000), period 48
    n, c, p = w.n, fs * BLOCK_S, fs
    for s in range(0, n, c):
        lo, hi = max(0, s - p), min(n, s + c + p)
        seg = resample_poly(w.read(lo, hi).astype(np.float64) / 32768, up, 1)
        N = len(seg)
        # scipy.signal.hilbert, in place
        spec = _fft_full(seg)
        del seg
        h = np.zeros(N)
        h[0] = 1
        h[1:(N + 1) // 2] = 2
        if N % 2 == 0:
            h[N // 2] = 1
        spec *= h
        del h
        z = _transform(spec, 1)
        z *= 1.0 / N
        del spec
        a, m = (s - lo) * up, min(c, n - s) * up
        for t in range(0, m, SUB):
            k = min(SUB, m - t)
            rot = cyc[np.arange(s * up + t, s * up + t + k) % 48]
            zz = z[a + t:a + t + k]
            # the complex product as separate real multiplies and adds: numpy's complex multiply loop
            # may fuse them (FMA) on some CPUs, and two roundings is what the IQ digests were made with
            o = np.empty(k, dtype="<c8")
            o.real = zz.real * rot.real - zz.imag * rot.imag
            o.imag = zz.real * rot.imag + zz.imag * rot.real
            yield o.tobytes()
        del z


# ---------------------------------------------------------------- build, tools, provenance

class RssMonitor:
    """Peak resident memory of the whole row: this process and every process it has started,
    summed, sampled from /proc every `interval` seconds, in total and per stage. With a limit, the
    first sample above it kills the row's child processes and the next check raises RunError, so
    a node that would swap fails the run instead (exit 2, never a BER result).

    Where /proc cannot be listed (a confined cluster slot exposes only /proc/self, and the slot's
    cgroup caps and measures the row's memory itself), the monitor falls back: each sample is this
    process's own RSS from /proc/self/statm plus the kernel's peak for the largest finished child
    (getrusage RUSAGE_CHILDREN), and the limit is applied to that. report() names the method used."""

    def __init__(self, limit_mb=None, interval=0.05):
        self.limit_mb, self.interval = limit_mb, interval
        self.peak_kb, self.stage_name, self.stage_peaks = 0, "start", {}
        self.exceeded = None
        self._stop = threading.Event()
        self._t = threading.Thread(target=self._loop, daemon=True)
        self._page_kb = os.sysconf("SC_PAGE_SIZE") // 1024
        self.tree_ok = True       # False once /proc cannot be listed: the fallback above is in use

    def start(self):
        self.sample()
        self._t.start()
        return self

    def stop(self):
        self._stop.set()
        if self._t.is_alive():
            self._t.join()
        self.sample()

    def stage(self, name):
        self.stage_name = name
        self.sample()

    def _tree(self):
        kids, me = {}, os.getpid()
        try:
            entries = os.listdir("/proc")
        except OSError:
            self.tree_ok = False
            return None
        for d in entries:
            if not d.isdigit():
                continue
            try:
                st = Path(f"/proc/{d}/stat").read_text()
                kids.setdefault(int(st[st.rindex(")") + 2:].split()[1]), []).append(int(d))
            except (OSError, ValueError):
                pass
        out, todo = [me], [me]
        while todo:
            for k in kids.get(todo.pop(), []):
                out.append(k)
                todo.append(k)
        return out

    def _fallback_kb(self):
        own = 0
        try:
            own = int(Path("/proc/self/statm").read_text().split()[1]) * self._page_kb
        except (OSError, ValueError, IndexError):
            own = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return own + resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss

    def sample(self):
        total, pids = 0, (self._tree() if self.tree_ok else None)
        if pids is None:
            total, pids = self._fallback_kb(), [os.getpid()]
        for pid in (pids if self.tree_ok else []):
            try:
                total += int(Path(f"/proc/{pid}/statm").read_text().split()[1]) * self._page_kb
            except (OSError, ValueError, IndexError):
                pass
        self.peak_kb = max(self.peak_kb, total)
        self.stage_peaks[self.stage_name] = max(self.stage_peaks.get(self.stage_name, 0), total)
        if self.limit_mb and total / 1024 > self.limit_mb and not self.exceeded:
            self.exceeded = (total / 1024, self.stage_name)
            for pid in pids:
                if pid != os.getpid():
                    try:
                        os.kill(pid, signal.SIGKILL)
                    except OSError:
                        pass

    def _loop(self):
        while not self._stop.wait(self.interval):
            self.sample()

    def check(self):
        if self.exceeded:
            raise RunError(f"peak RSS {self.exceeded[0]:.0f} MB in stage {self.exceeded[1]} is over "
                           f"--max-rss-mb {self.limit_mb:g}: run stopped (a node this small would swap)")

    def peak_mb(self):
        """Sampled peak of the row, never below the kernel's own peak for this process or for the
        largest child (resource.getrusage), which catches a spike between two samples."""
        kern = max(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                   resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
        return round(max(self.peak_kb, kern) / 1024, 1)

    def report(self):
        return {"peak_mb": self.peak_mb(), "limit_mb": self.limit_mb,
                "runner_python_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
                "by_stage_mb": {k: round(v / 1024, 1) for k, v in self.stage_peaks.items()},
                "method": ("sum of resident set sizes of this process and its descendants, sampled from "
                           "/proc every 50 ms, floored by getrusage ru_maxrss") if self.tree_ok else
                          ("/proc not listable (confined slot): this process's RSS from /proc/self/statm plus "
                           "getrusage RUSAGE_CHILDREN ru_maxrss of the largest finished child, sampled every 50 ms; "
                           "the slot's cgroup enforces and measures the row's memory")}


MON = None     # the RssMonitor of the run in progress, if any
PROG = None    # the progress-file writer of the run in progress (--progress), if any


def _check_mon():
    if MON:
        MON.check()


def _run(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    _check_mon()
    return r


def _run_to(cmd, out_path, blocks=None):
    """Run cmd with its stdout (and stderr, beside it) in files; `blocks` feeds its stdin in pieces.
    Returns (returncode, stderr tail)."""
    err_path = Path(str(out_path) + ".err")
    with open(out_path, "wb") as fo, open(err_path, "wb") as fe:
        p = subprocess.Popen([str(c) for c in cmd], stdin=subprocess.PIPE if blocks is not None else None,
                             stdout=fo, stderr=fe)
        if blocks is not None:
            try:
                for b in blocks:
                    p.stdin.write(b)
            except BrokenPipeError:
                pass
            finally:
                try:
                    p.stdin.close()
                except BrokenPipeError:
                    pass
        rc = p.wait()
    _check_mon()
    tail = err_path.read_bytes()[-300:].decode("utf-8", "replace")
    err_path.unlink()
    return rc, tail


def git(*args):
    try:
        r = _run(["git", "-C", REPO, *args])
    except OSError:                  # no git installed
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


COMMIT_RE = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")


def repo_state(modem_commit=None, git_metadata=True):
    """(commit, tree_dirty) for the record.

    git_metadata False: no git call at all; the commit is the one given, or "", and tree_dirty is
    False (unknown, as in any checkout git cannot read). Otherwise git is asked; a commit given with
    --modem-commit must equal `git rev-parse HEAD` when the tree is a git checkout, and is used as
    is when it is not (a bundle has no .git, or no git is installed)."""
    if modem_commit is not None and not COMMIT_RE.fullmatch(modem_commit):
        raise RunError(f"--modem-commit {modem_commit!r}: expected a full lowercase hex commit id (40 digits)")
    if not git_metadata:
        return modem_commit or "", False
    commit = git("rev-parse", "HEAD")
    if modem_commit is not None:
        if commit and commit != modem_commit:
            raise RunError(f"--modem-commit {modem_commit} is not this checkout's HEAD {commit}")
        commit = commit or modem_commit
    dirty = [l for l in git("status", "--porcelain", "--untracked-files=no").splitlines() if l]
    return commit, bool(dirty)


def build_flags(build):
    out = {}
    for d, label in (("bM", "m110-modem"), ("dsp", "appc")):
        cache = Path(build) / d / "CMakeCache.txt"
        if cache.exists():
            t = cache.read_text()
            out[label] = {k: (re.search(rf"^{k}:\w+=(.*)$", t, re.M) or [None, ""])[1]
                          for k in ("CMAKE_BUILD_TYPE", "CMAKE_CXX_FLAGS", "CMAKE_CXX_FLAGS_RELEASE",
                                    "CMAKE_CXX_COMPILER")}
    return out


class Tools:
    """Binary locations under one build directory made by `sh build.sh <dir>`."""

    def __init__(self, build):
        self.build = Path(build).resolve()

    def path(self, name):
        sub = {"appc_tx": "dsp", "appc_rx": "dsp"}.get(name, "bM/bin")
        if name == "m110d_chan":
            return self.build / "conformance" / "m110d_chan"
        return self.build / sub / name

    def require(self, name):
        p = self.path(name)
        if not p.exists():
            if name == "m110d_chan":
                return self.build_chan()
            raise RunError(f"{p} is missing: build with `JOBS=4 sh build.sh {self.build}`")
        return p

    CHAN_FLAGS = ["-O2", "-std=c++17", "-fno-fast-math", "-ffp-contract=off"]

    def build_chan(self):
        """The simulator is a test tool built from the repo's own source, outside the modem build."""
        out = self.path("m110d_chan")
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(f".{os.getpid()}.tmp")
        src = REPO / "third_party/m110-modem/m110d_chan/main.cpp"
        r = _run(["g++", *self.CHAN_FLAGS, "-o", tmp, src])
        if r.returncode:
            raise RunError("building m110d_chan failed: " + r.stderr[-400:])
        os.replace(tmp, out)
        return out


def chan_version():
    h = hashlib.sha256()
    for p in ("third_party/m110-modem/m110d_chan/main.cpp", "third_party/m110-modem/src/channel/appe_channel.h"):
        h.update((REPO / p).read_bytes())
    return "in-repo source, sha256 of main.cpp+appe_channel.h " + h.hexdigest()[:16]


def host_type():
    cpu = ""
    try:
        cpu = re.search(r"model name\s*:\s*(.*)", Path("/proc/cpuinfo").read_text()).group(1)
    except Exception:
        pass
    return {"machine": platform.machine(), "cpu": cpu, "cores": os.cpu_count(),
            "os": f"{platform.system()} {platform.release()}", "python": platform.python_version()}


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ---------------------------------------------------------------- channel

def channel_spec(row, snr_db):
    """Translate the row's channel into m110d_chan options. Returns (args, description)."""
    ch = row["channel"]
    args = ["--snr", f"{snr_db:g}", "--noise-bw", "3000"]
    paths = ch["path_delays_ms"]
    fbw = ch.get("fading_bw_hz_2sigma")
    if len(paths) == 1:
        args += ["--preset", "awgn"]
    else:
        d = fbw if (ch.get("fading") and fbw) else 0
        for dl in paths:
            args += ["--path", f"{dl:g}:0:{d:g}"]
    fo = ch.get("freq_offset_hz")
    if isinstance(fo, dict):
        args += ["--sweep", f"{fo['max']:g}:{fo['rate_hz_per_s']:g}:{fo['min']:g}"]
    elif fo:
        args += ["--foff", f"{fo:g}"]
    desc = {"model": ch["model"], "paths": len(paths), "path_delays_ms": paths,
            "fading_bw_hz_2sigma": fbw, "freq_offset_hz": fo, "snr_db": snr_db,
            "snr_bandwidth_hz": 3000, "noise_bandwidth_note": row.get("snr_bandwidth")}
    return args, desc


def run_m110d_chan(tools, args, seed, src, dst):
    exe = tools.require("m110d_chan")
    cmd = [exe, "--seed", str(seed), *args, src, dst]
    r = _run(cmd)
    if r.returncode:
        raise RunError(f"m110d_chan exit {r.returncode}: {r.stderr[-300:]}")
    kv = dict(l.split("=", 1) for l in r.stdout.splitlines() if "=" in l)
    if kv.get("clipped") != "0":
        raise RunError(f"simulator reported clipping (clipped={kv.get('clipped')}): run invalid")
    return cmd, kv


def codec2_exe(scratch):
    """Build codec2 `ch` from the pinned upstream commit, fetched into the scratch dir (never vendored)."""
    root = Path(scratch) / f"codec2-{CODEC2_COMMIT[:8]}"
    exe = root / "ch"
    if exe.exists():
        return exe
    root.mkdir(parents=True, exist_ok=True)
    steps = [["git", "-C", root, "init", "-q"],
             ["git", "-C", root, "remote", "add", "origin", CODEC2_URL],
             ["git", "-C", root, "fetch", "-q", "--depth", "1", "origin", CODEC2_COMMIT],
             ["git", "-C", root, "checkout", "-q", "FETCH_HEAD"]]
    for s in steps:
        r = _run(s)
        if r.returncode and "remote origin already exists" not in r.stderr:
            raise RunError(f"codec2 fetch failed: {r.stderr[-300:]}")
    got = _run(["git", "-C", root, "rev-parse", "HEAD"]).stdout.strip()
    if got != CODEC2_COMMIT:
        raise RunError(f"codec2 checkout is {got}, expected {CODEC2_COMMIT}")
    r = _run(["gcc", "-O2", "-I", root / "src", "-I", root, "-o", exe,
              root / "src/ch.c", root / "src/ch_fdmdv.c", "-lm"])
    if r.returncode:
        raise RunError("building codec2 ch failed: " + r.stderr[-400:])
    return exe


def run_codec2(row, snr_db, seed, x, fs, work, scratch):
    """Cross-check path: codec2 ch at 8 kHz, the set SNR raised by 3.01 dB (REPORT.md)."""
    sys.path.insert(0, str(REPO / "conformance" / "simulator"))
    try:
        import adapters
    except ImportError as e:      # the dev-only codec2 adapter still designs its filters with scipy
        raise RunError(f"--sim codec2 needs scipy, which the runner itself does not: {e}")
    ch = row["channel"]
    delays = ch["path_delays_ms"]
    if len(delays) == 1 and not isinstance(ch.get("freq_offset_hz"), (dict, int, float)):
        paths = []
    elif len(delays) == 2 and ch.get("fading") and ch.get("fading_bw_hz_2sigma") and not ch.get("freq_offset_hz"):
        paths = [(0.0, float(ch["fading_bw_hz_2sigma"])), (float(delays[1]), float(ch["fading_bw_hz_2sigma"]))]
    else:
        raise Gap("codec2 ch makes AWGN and two-path Rayleigh only: this row's channel has a frequency "
                  "offset, sweep or static multipath")
    exe = codec2_exe(scratch)
    sim = adapters.Codec2Ch(exe)
    y = sim.run(x.astype(float), fs, paths, snr_db + CODEC2_SNR_CORRECTION_DB, seed, work)
    return _i16(y), {"exe": str(exe), "paths": paths, "snr_set_db": round(snr_db + CODEC2_SNR_CORRECTION_DB, 2)}


# ---------------------------------------------------------------- TX and RX

def transmit(plan, tools, row, nbits, seed, work, sim_fs, timing):
    """Write the known data to a file in pieces, run the transmitter, and leave its audio as a
    WAV at sim_fs (16-bit mono). Returns (WAV path, tx command list, SHA-256 of the data)."""
    fam, mode = plan["family"], plan["mode"]
    inp, wav, sig = work / "in.bin", work / "tx.wav", work / "sig.wav"
    h = hashlib.sha256()
    with open(inp, "wb") as f:
        for piece in data_chunks(row, nbits, seed):
            h.update(piece)
            f.write(piece)
    t0 = time.monotonic()
    if fam == "serial":
        cmd = [tools.require("modem_tx_wav"), "--mode", mode, inp, wav]
    elif fam == "appc":
        cmd = [tools.require("appc_tx"), "--mode", mode, "--out-rate", sim_fs, "--in", inp,
               "--out", wav]
    else:
        cmd = [tools.require("m110d_tx"), "--wid", plan["wid"], "--il", "l", "--superframes", 20,
               "--rate", sim_fs, "--in", inp, "-o", wav]
    r = _run(cmd)
    inp.unlink()
    if r.returncode:
        raise RunError(f"{Path(str(cmd[0])).name} exit {r.returncode}: {r.stderr[-300:]}")
    convert_wav(wav, sig, sim_fs, remove_src=True)
    _check_mon()
    timing["tx_s"] = time.monotonic() - t0
    return sig, [str(c) for c in cmd], h.hexdigest()


def _hex_messages(text):
    msgs, cur = [], None
    for line in text.splitlines():
        if line.startswith("msg="):
            cur = {"head": dict(re.findall(r'(\w+)="?([^"\s]+)', line)), "hex": b""}
            msgs.append(cur)
        elif cur is not None and line.startswith("  hex="):
            cur["hex"] = bytes.fromhex(line[6:].strip())
    return msgs


LINE_LIMIT = 1 << 20


def parse_m110a_messages(stdout_path, work):
    """m110a_rx's stdout, read in pieces: (message count, head dict and file of the longest message's
    bytes, or None). The bytes of each message go to a file as they are decoded from the hex line;
    the first of the longest wins, as `max` over the messages did."""
    best, count, cur, fh, carry, mid, in_hex = None, 0, None, None, "", False, False

    def close_cur():
        nonlocal best, fh
        if fh:
            fh.close()
            fh = None
        if cur is not None:
            if best is None or cur["size"] > best["size"]:
                if best is not None:
                    best["path"].unlink()
                best = cur
            else:
                cur["path"].unlink()

    with open(stdout_path, "rb") as f:
        while True:
            line = f.readline(LINE_LIMIT)
            if not line:
                break
            cont = mid
            mid = not line.endswith(b"\n")
            if not cont:
                in_hex = False
                if line.startswith(b"msg="):
                    close_cur()
                    count += 1
                    text = line.decode("utf-8", "replace")
                    cur = {"head": dict(re.findall(r'(\w+)="?([^"\s]+)', text.splitlines()[0])), "size": 0,
                           "path": work / f"rx_msg{count}.bin"}
                    fh, carry = open(cur["path"], "wb"), ""
                    continue
                if cur is not None and line.startswith(b"  hex="):
                    in_hex, carry, line = True, "", line[6:]
                else:
                    continue
            elif not in_hex:
                continue
            txt = carry + "".join(line.decode("ascii", "replace").split())
            keep = len(txt) - len(txt) % 2
            carry = txt[keep:]
            if keep:
                b = bytes.fromhex(txt[:keep])
                fh.write(b)
                cur["size"] += len(b)
    if carry and in_hex:
        raise ValueError("odd-length hex")
    close_cur()
    return count, best


def decode_escaped_text(stdout_path, out_path):
    """m110d_rx prints the delivered bytes as text=...: printable ASCII as is and every other byte
    (and the backslash) as \\xNN. Read the stdout in pieces. Returns the key=value lines other than
    the text line as a dict (the last text line's bytes go to out_path)."""
    kv, rx = {}, re.compile(rb"\\x([0-9a-f]{2})")
    out, carry, mid, in_text, acc = None, b"", False, False, b""
    with open(stdout_path, "rb") as f:
        while True:
            line = f.readline(LINE_LIMIT)
            if not line:
                break
            cont, mid = mid, not line.endswith(b"\n")
            if not cont:
                in_text = False
                if line.startswith(b"text="):
                    if out:
                        out.close()
                    out, carry, in_text, line = open(out_path, "wb"), b"", True, line[5:]
                else:
                    acc = line
            elif not in_text:
                acc += line
            if not in_text:
                if not mid:
                    text = acc.decode("utf-8", "replace").rstrip("\r\n")
                    if "=" in text:
                        k, v = text.split("=", 1)
                        kv[k] = v
                continue
            data = carry + line.rstrip(b"\r\n")
            cut = len(data)
            for j in range(max(0, len(data) - 3), len(data)):   # an escape cut by the end of the piece
                if data[j:j + 1] == b"\\":
                    cut = j
                    break
            carry = data[cut:]
            out.write(rx.sub(lambda m: bytes([int(m[1], 16)]), data[:cut]))
    if out:
        out.write(rx.sub(lambda m: bytes([int(m[1], 16)]), carry) if carry else b"")
        out.close()
    return kv, bool(out)


def receive(plan, tools, sig, work, expect_bytes, timing, rx_path="file", stream_pace=0.0):
    """Decode the signal WAV `sig`. Returns (file of the bytes delivered, status dict, rx command list).
    rx_path "stream": `sig` is the 48 kHz station stream and the live receivers decode it (stream_rx.py)."""
    if rx_path == "stream":
        import stream_rx
        return stream_rx.receive_stream(plan, tools, sig, work, timing, stream_pace)
    fam, t0 = plan["family"], time.monotonic()
    maxs = int(expect_bytes * 8 / max(plan["rate_bps"], 1)) + 600
    got = work / "got.bin"
    if fam == "serial":
        cmd = [tools.require("m110a_rx"), "--format", "cf32", "--rate", IQ_RATE, "--offset", IQ_OFFSET_HZ, "--dial", 0,
               "--max-secs", maxs, "-"]
        so = work / "rx.out"
        rc, tail = _run_to(cmd, so, blocks=iq_blocks(sig))
        if rc not in (0, 1):
            raise RunError(f"m110a_rx exit {rc}: {tail}")
        n, best = parse_m110a_messages(so, work)
        so.unlink()
        st = {"messages": n}
        if best:
            h = best["head"]
            st.update(acquired=True, eom=h.get("eom") == "1", success=h.get("success") == "1",
                      mode_decoded=h.get("mode"), quality_db=h.get("quality_db"))
            os.replace(best["path"], got)
        else:
            st.update(acquired=False, eom=False, success=False)
            got.write_bytes(b"")
    elif fam == "appc":
        cmd = [tools.require("appc_rx"), "--out-dir", work, sig]
        r = _run(cmd)
        if r.returncode:
            raise RunError(f"appc_rx exit {r.returncode}: {r.stdout[-200:]}{r.stderr[-200:]}")
        rows = [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
        bursts = [b for b in rows if b.get("type") == "burst"]
        files = sorted(work.glob("rx_b*.bin"))
        pick = files[0] if len(files) == 1 else (max(files, key=lambda q: q.stat().st_size) if files else None)
        if pick:
            os.replace(pick, got)
        else:
            got.write_bytes(b"")
        st = {"messages": len(bursts), "acquired": bool(bursts), "eom": bool(bursts and bursts[0].get("eom")),
              "mode_decoded": bursts[0].get("mode") if bursts else None,
              "success": bool(bursts and bursts[0].get("eom"))}
        for f in files:
            f.unlink(missing_ok=True)
    else:
        cmd = [tools.require("m110d_rx"), sig]
        so = work / "rx.out"
        rc, tail = _run_to(cmd, so)
        if rc:
            raise RunError(f"m110d_rx exit {rc}: {tail}")
        kv, have_text = decode_escaped_text(so, work / "text.bin")
        so.unlink()
        acq = kv.get("acquired") == "1" and kv.get("wid_checksum") == "ok"
        if kv.get("payload") == "decoded" and have_text:
            os.replace(work / "text.bin", got)
        else:
            got.write_bytes(b"")
            (work / "text.bin").unlink(missing_ok=True)
        st = {"messages": 1 if acq else 0, "acquired": acq, "eom": kv.get("eom") == "1", "success": kv.get("eom") == "1",
              "mode_decoded": f"WID{kv.get('wid')} {kv.get('interleaver')}"}
    timing["rx_s"] = time.monotonic() - t0
    return got, st, [str(c) for c in cmd]


# ---------------------------------------------------------------- one line

def known_bad_steps(snr_row, sync, snr_offset=None):
    """SNRs (dB) the known-bad pre-check tries, in order, stopping at the first failing row.
    An explicit offset is one fixed step. Otherwise the offset steps down from the row's SNR (10, 20,
    30 dB below), so the control still fails a receiver strong enough to survive 10 dB under. A sync
    row, or a row at 40 dB or more, starts at BAD_FLOOR_DB and steps 10 dB lower from there."""
    if snr_offset is not None:
        return [snr_row - snr_offset]
    if sync or snr_row >= 40:
        return [BAD_FLOOR_DB - (o - BAD_OFFSETS_DB[0]) for o in BAD_OFFSETS_DB]
    return [snr_row - o for o in BAD_OFFSETS_DB]


def run_line(row_id, *, seconds=None, bits=None, data_seed=1, chan_seed=1, sim="m110d_chan",
             precheck=None, build=None, out=None, work=None, keep=False, snr_offset=None, scratch=None,
             max_rss_mb=None, progress=None, modem_commit=None, git_metadata=True,
             rx_path="file", stream_pace=0.0):
    """Run one row. precheck is None, 'zero' (no channel) or 'known-bad' (SNR far below the row's).
    Returns (record, exit_code). Raises RunError or Gap."""
    rows = load_rows()
    if row_id not in rows:
        raise RunError(f"unknown row id {row_id!r}")
    row = rows[row_id]
    if rx_path not in RX_PATHS:
        raise RunError(f"unknown receive path {rx_path!r}: {', '.join(RX_PATHS)}")
    plan = plan_row(row)
    commit, _ = repo_state(modem_commit, git_metadata)     # before any work: a bad commit fails fast
    build = Path(build or os.environ.get("CONF_BUILD") or REPO / "build")
    tools = Tools(build)
    scratch = Path(scratch or os.environ.get("CONF_SCRATCH") or REPO / ".scratch")
    out = Path(out or REPO / "conformance" / "runs")
    out.mkdir(parents=True, exist_ok=True)
    work = Path(work or scratch / "work") / f"{row_id}.{os.getpid()}"
    work.mkdir(parents=True, exist_ok=True)
    timing, started = {}, now()
    t_start = time.monotonic()
    global MON
    MON = RssMonitor(max_rss_mb).start()
    global PROG
    PROG = Progress(progress, stage_fn=lambda: MON.stage_name, peak_fn=lambda: MON.peak_mb()).start() \
        if progress else None
    try:
        return _run_line(row, plan, tools, scratch, out, work, locals_=dict(
            seconds=seconds, bits=bits, data_seed=data_seed, chan_seed=chan_seed, sim=sim,
            precheck=precheck, snr_offset=snr_offset, build=build,
            commit=commit, modem_commit=modem_commit, git_metadata=git_metadata, rx_path=rx_path,
            stream_pace=stream_pace), timing=timing, started=started,
            t_start=t_start)
    finally:
        if PROG:
            PROG.stop()
            PROG = None
        MON.stop()
        MON = None
        if not keep:
            shutil.rmtree(work, ignore_errors=True)


def _run_line(row, plan, tools, scratch, out, work, locals_, timing, started, t_start):
    L = locals_
    sim, precheck = L["sim"], L["precheck"]
    if sim not in SIM_FS:
        raise RunError(f"unknown simulator {sim!r}")
    rate = plan["rate_bps"]
    sync = row["kind"] == "sync"
    # duration and bit count
    override = None
    if L["bits"] is not None:
        nbits, override = (L["bits"] // 8) * 8, f"--bits {L['bits']}"
    elif L["seconds"] is not None:
        nbits, override = (int(rate * L["seconds"]) // 8) * 8, f"--seconds {L['seconds']}"
    elif precheck:
        nbits, override = (int(rate * ZERO_SECONDS) // 8) * 8, f"pre-check default {ZERO_SECONDS} s"
    else:
        nbits = (rate * default_duration_s(row)) // 8 * 8
    full_bits = rate * default_duration_s(row)
    if row.get("min_bits"):
        full_bits = row["min_bits"]
    sim_fs = SIM_FS[sim]
    snr_row = row["snr_db"]
    steps = known_bad_steps(snr_row, sync, L["snr_offset"]) if precheck == "known-bad" else [snr_row]
    snr_used = snr_row
    # modulate
    MON.stage("tx")
    sig, tx_cmd, data_sha = transmit(plan, tools, row, nbits, L["data_seed"], work, sim_fs, timing)
    signal_s = Wav(sig).n / sim_fs
    tried, spent = [], {}
    for snr_used in steps:
        sim_rec, chan_desc = None, None
        t0 = time.monotonic()
        MON.stage("channel")
        if precheck == "zero":
            y = sig
            chan_desc = {"model": "none", "note": "zero impairment: transmitter audio goes straight to the receiver"}
        else:
            chan_args, chan_desc = channel_spec(row, snr_used)
            if sim == "m110d_chan":
                cmd, kv = run_m110d_chan(tools, chan_args, L["chan_seed"], sig, work / "chan_out.wav")
                sim_rec = {"name": "m110d_chan", "version": chan_version(), "commit": L["commit"],
                           "exe": str(cmd[0]), "command": [str(c) for c in cmd],
                           "build_flags": " ".join(Tools.CHAN_FLAGS), "sample_rate_hz": sim_fs,
                           "reported": {k: kv.get(k) for k in ("signal_power_dbfs", "out_gain_db", "clipped",
                                                               "noise_power_dbfs_fullband", "active_s", "freq_range_hz")}}
                y = work / "chan_out.wav"
            else:
                fs0, x0 = read_wav(sig)      # the cross-check simulator takes the whole signal: not bounded
                yy, info = run_codec2(row, snr_used, L["chan_seed"], x0, sim_fs, work, scratch)
                del x0
                y = work / "chan_out.wav"
                wr = WavWriter(y, sim_fs)
                wr.write(yy)
                wr.close()
                del yy
                sim_rec = {"name": "codec2 ch", "version": "drowe67/codec2 src/ch.c", "commit": CODEC2_COMMIT,
                           "exe": info["exe"], "command": "adapters.Codec2Ch (conformance/simulator/adapters.py)",
                           "sample_rate_hz": sim_fs, "snr_correction_db": CODEC2_SNR_CORRECTION_DB,
                           "note": "unseeded noise (rand()): not repeatable; seed drives the fading file only",
                           **{k: v for k, v in info.items() if k != "exe"}}
        # All impairment steps must start with the same clean transmitted WAV.
        if y != sig and snr_used == steps[-1]:
            sig.unlink()
        timing["chan_s"] = time.monotonic() - t0
        # demodulate
        rx_fs = sim_fs
        rx_in = work / "rx.wav"
        if plan["family"] == "appc" and rx_fs != 9600:
            rx_fs = 9600
        if L["rx_path"] == "stream":
            rx_fs = 48000                    # the station's RTP stream
        convert_wav(y, rx_in, rx_fs, remove_src=True)
        MON.stage("rx")
        if L["rx_path"] == "stream":
            got, st, rx_cmd = receive(plan, tools, rx_in, work, nbits // 8, timing, "stream", L["stream_pace"])
        else:
            got, st, rx_cmd = receive(plan, tools, rx_in, work, nbits // 8, timing)
        rx_in.unlink(missing_ok=True)
        # score
        MON.stage("score")
        h = hashlib.sha256()
        with open(got, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
        got_sha = h.hexdigest()
        if PROG:
            PROG.scored(0)
            PROG.set_total(nbits)
        res = count_errors_stream(data_chunks(row, nbits, L["data_seed"]), got, PROG.scored if PROG else None)
        got.unlink()
        max_err = pass_line_errors(row.get("max_ber"), res["bits_sent"])
        if sync:
            met = st["acquired"] and st["eom"] and res["missing_bits"] == 0 and res["extra_bits"] == 0
            pass_line = {"basis": SYNC_SNR_NOTE, "max_ber": None, "max_errors": None}
        else:
            met = st["acquired"] and res["bit_errors"] <= max_err
            pass_line = {"max_ber": row["max_ber"], "max_errors": max_err,
                         "basis": f"floor(max_ber x bits_sent) = floor({row['max_ber']} x {res['bits_sent']})"}
        if precheck == "zero":
            pass_line = {"max_ber": 0, "max_errors": 0, "basis": "zero-impairment pre-check: no errors allowed",
                         "table_max_ber": row.get("max_ber")}
            met = st["acquired"] and res["bit_errors"] == 0 and res["missing_bits"] == 0
        result = "pass" if met else "fail"
        tried.append({"offset_db": snr_row - snr_used, "snr_db": snr_used, "bit_errors": res["bit_errors"],
                      "result": result})
        for k in ("chan_s", "rx_s"):
            spent[k] = spent.get(k, 0) + timing[k]
        if precheck == "known-bad" and result == "fail":
            break
    timing.update(spent)
    full = (override is None and sim == "m110d_chan" and precheck is None)
    if precheck:
        rclass = "precheck-" + precheck
    elif sim != "m110d_chan":
        rclass = "cross-check"
    else:
        rclass = "conformance" if full else "short-run"
    satisfied = (result == "pass") if precheck != "known-bad" else (result == "fail")
    code = (EXIT_PASS if satisfied else EXIT_FAIL) if precheck else (EXIT_PASS if met else EXIT_FAIL)
    commit, dirty = repo_state(L["modem_commit"], L["git_metadata"])
    rec = {
        "schema": SCHEMA, "record_class": rclass, "conformance": bool(full),
        "edition": row["edition"], "row_id": row["id"], "table": row["table"], "kind": row["kind"],
        "source": row["source"], "procedure_source": row.get("procedure_source"),
        "rate_bps": rate, "interleaver": row["interleaver"], "waveform": row.get("waveform"),
        "mode_run": {"mode": plan["mode"], "family": plan["family"], "bandwidth_khz": plan["bandwidth_khz"],
                     "tx_tool": plan["tx"], "rx_tool": plan["rx"]},
        "channel": chan_desc,
        "simulator": sim_rec,
        "modem": {"repository": "Alex-Pennington/mARScom-modem", "commit": commit, "tree_dirty": dirty,
                  "build_flags": build_flags(L["build"]),
                  "tx_command": tx_cmd, "rx_command": rx_cmd},
        "seeds": {"data": L["data_seed"], "channel": None if precheck == "zero" else L["chan_seed"]},
        "data": {"pattern": pattern_name(row), "sha256": data_sha,
                 "bits": res["bits_sent"]},
        "duration": {"signal_s": round(signal_s, 3), "full_bits": full_bits,
                     "override": override, "full_length": override is None},
        "bits_sent": res["bits_sent"], "bit_errors": res["bit_errors"],
        "alignment": {k: res[k] for k in ("method", "delivered_bits", "missing_bits", "extra_bits", "slip_hint")},
        "receiver": st, "received_sha256": got_sha,
        "pass_line": pass_line, "result": result, "run_status": "complete",
        "run_time": {"start": started, "end": now(), "host_type": host_type(),
                     "compute_s": {k: round(v, 3) for k, v in timing.items()},
                     "wall_s": round(time.monotonic() - t_start, 3), "memory": MON.report()},
    }
    if precheck:
        rec["precheck"] = {"kind": precheck, "expected": "pass" if precheck == "zero" else "fail",
                           "satisfied": satisfied, "snr_row_db": snr_row, "snr_used_db": snr_used}
        if precheck == "known-bad":
            rec["precheck"]["offset_db"] = snr_row - snr_used
            rec["precheck"]["steps"] = tried
            if not satisfied:
                rec["precheck"]["note"] = "no step failed the row: the control is unsatisfied"
    if L["rx_path"] == "stream":
        # additive: a file record has no rx_path key and is byte for byte what it was
        rec["rx_path"] = "stream"
        rec["mode_run"]["rx_tool"] = Path(rx_cmd[0]).name
        rec["rx_stream"] = {"input": "s16le mono 48 kHz, 10 ms pieces (tools/live_110a.py RATE)",
                            "pace": (f"{L['stream_pace']:g} x real time" if L["stream_pace"] else "unpaced"),
                            "tail_s": __import__("stream_rx").STREAM_TAIL_S,
                            "station_code": {"serial": "tools/live_110a.py Modem and Dte",
                                             "appc": "tools/live_110a.py AppC",
                                             "appd": "tools/live_110d.py Audio and ModemOutput"}[plan["family"]]}
        if plan["family"] == "appd":
            rec["rx_stream"]["resample_poly"] = "runner_lib.resample_poly (bit-identical to scipy.signal.resample_poly)"
    if L["sim"] != "m110d_chan":
        rec["note"] = "cross-check record: independent simulator, not a conformance record"
    name = f"{row['id']}__{rclass}__d{L['data_seed']}c{L['chan_seed']}{STREAM_SUFFIX if L['rx_path'] == 'stream' else ''}.json"
    out.mkdir(parents=True, exist_ok=True)
    text = json.dumps(rec, indent=1, sort_keys=False)
    # a public record names no local directory: the work dir (it carries the pid), the repo, the home dir
    for prefix, label in ((str(work), "<work>"), (str(work.resolve()), "<work>"), (str(REPO), "<repo>"),
                          (str(Path.home()), "~")):
        text = text.replace(prefix, label)
    (out / name).write_text(text + "\n")
    rec["_path"] = str(out / name)
    return rec, code
