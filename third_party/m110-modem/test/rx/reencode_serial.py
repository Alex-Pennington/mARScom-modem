"""Check decoded 110D (Appendix D, 3 kHz) and 110B Appendix C bytes against the received signal.

usage: python3 -I reencode_serial.py CAPTURE.wav --waveform 110d|appc --mode MODE --bytes FILE --tx BIN
       [--start S] [--offset-hz F] [--no-eom] [--variant N]

The same question reencode_check.py asks of 110A: are the decoded bytes the ones sent? The bytes are
sent again with this repo's transmitter (BIN: m110d_tx or appc_tx) and its symbols are compared with
the received ones. MODE is "WID6 long" (110D) or "3200L" (Appendix C). --start: the receiver's
burst start, s. --offset-hz: the carrier above 1800 Hz. One line of JSON on stdout:
  {"exit": 0, "verdict": "real" | "NOT REAL" | "NOT VERIFIABLE", "why": "...", "blocks": [...],
   "report_bytes": N, "report_sha256_prefix": "12 hex digits"}
report_*: the bytes this run read from --bytes and re-sent. blocks are numbered from 1.

How a block (one interleaver block) is judged:
  - The reference symbols are placed on the audio by correlation (lag, clock drift, carrier).
  - A time-varying channel is fitted by least squares to the reference, SEG symbols held out at a
    time, so no symbol takes part in the model that judges it. The held-out residual through the
    matched filter gives each symbol as received, y. The noise at a symbol is the larger of what
    the known symbols (mini-probes, mode blocks) and the data around it show.
  - A data symbol (WID 0: a 32-chip Walsh symbol) is far off when another point than the sent one
    fits it better by more than TAU noise powers, as in reencode_check.py.
  - "NOT REAL": far-off data symbols less likely than ALPHA for right bytes, given the far-off
    known symbols (RHO), and not clustered (below); or the known symbols alone give a channel that decides them (GROSS_PROBE
    right) while the data it decides agree with less than GROSS_SHARE of the excess over chance.
    This second rule holds for PSK only (a dense QAM constellation is not comparable with the
    8PSK probes: clipping alone took right 64QAM bytes to 0.39 agreement with probes at 1.0), and
    not where the block's symbols fit the audio ELSEWHERE times better at another time: samples
    lost or added (a whole frame leaves the probes fitting and every data symbol wrong).
  - "real": no data symbol far off, AND the smallest error of the mode's code (dsym symbols, from
    the free distance) would show with odds POWER, measured on the block.
  - Anything else: "NOT VERIFIABLE".
MIL-STD-188-110 does not define a content check: these rules are this project's. TAU, ALPHA and RHO
are reencode_check.py's; the rest are calibrated by tests/test_reencode_serial.py.

Clustered: the n >= 2 far-off data symbols of a block of N lie within w symbols, w is under a
tenth of N (CLUSTER_SPAN), and n symbols spread over the block would fall that close with odds
under CLUSTER (about n (w/N)^(n-1)). The interleaver spreads a wrong code word over its whole
block; damage to the audio stays where it is (samples lost or added put 2 to 8 far-off symbols at
the cut of right bytes). Such a block is "NOT VERIFIABLE". The rule is a share of the block, not a
data frame: many blocks are one frame, where a frame rule would never let a block be wrong.
CLUSTER = 0.01 and CLUSTER_SPAN = 0.1 are this project's engineering choices, round figures. The
odds let a truly spread set pass for a cluster about once in a hundred at n = 2, far less often
beyond; with hundreds of symbols the odds alone would call most of a block a cluster, hence the
span. One far-off symbol has no span and is judged by the count alone.

Known limit: damaged audio can still read "NOT REAL" for the right bytes. The hold-out (new seeds,
run once on this code) gave 3 such of 441 damaged right-byte trials, all with samples zeroed: 1 of
105 with one zeroed stretch alone, 2 of 105 with a gap, clipping and 1 Hz fading together, and
none of 105 removed, 105 inserted or 21 clipped alone. A zeroed stretch has two edges; far-off
symbols at both are further apart than CLUSTER allows. Undamaged audio: 0 of 180. False "real":
0 of 1242. The caller keeps a withheld payload beside the recording, so nothing is lost.

ELSEWHERE = 2.0 is this project's engineering choice; no standard gives it. It was chosen by
argument, not fitted or swept: a block moved in time by lost or added samples correlates with its
whole reference there, several times its power at the block's place, while wrong bytes correlate at
another time no better than the probes they share do. A block's row says "slipped" when this alone
kept it from "NOT REAL". The cases that led to the rule are no evidence for it; the hold-out
set in tests/test_reencode_serial.py is.

The payload is never printed.
"""
import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import median_filter
from scipy.signal import fftconvolve, resample_poly
from scipy.stats import norm, poisson

FS, SPS, FC, BAUD = 9600, 4, 1800.0, 2400.0
TAU, ALPHA, RHO = 15, 1e-6, 2.0
POWER = 0.999       # "real": the smallest code error shows with these odds
WEAK_MAX = 0.1      # "real": at most this share of units where one wrong symbol shows with odds under 0.5
ELSEWHERE = 2.0     # correlation power at another time, over that at the block's place, that shows a timing fault
CLUSTER = 0.01      # odds under this that spread symbols fall as close as the far-off ones: damage, not wrong bytes
CLUSTER_SPAN = 0.1  # and only within this share of the block
SLIP = FS           # samples either side searched for it (1 s)
SAME = 0.003        # a squared difference under this is the sent point itself (256QAM's closest are 0.01 apart)
GROSS_PROBE = 0.95  # the known-symbols-only fit must decide this share of known symbols to call data wrong
GROSS_SHARE = 0.7   # ... and the data agree with less than this share of that excess over chance
SEG = 16            # symbols held out at a time
CHUNK = 4096        # units judged at a time: 256 candidates over a 610 s burst would not fit in memory
TRACK = 96          # segments the first lag is taken from, and then it follows the clock
PRE, POST = 6, 10   # channel taps before and after a symbol (symbols); 2 ms of multipath is 4.8
WINDOWS = (64, 128, 384)  # training symbols either side of a held-out segment; the known symbols choose

# 110D: waveform -> (U, K, free distance x repeats, data points or None for QAM) (Tables D-XI,
# D-XII, D-L) and frames per interleaver block, ultra-short to long. WID 0: Walsh, no frames.
D_MODE = {1: (48, 48, 40, 2), 2: (48, 48, 20, 2), 3: (96, 32, 12, 2), 4: (96, 32, 6, 2),
          5: (256, 32, 5, 2), 6: (256, 32, 5, 4), 7: (256, 32, 5, 8), 8: (256, 32, 5, None),
          9: (256, 32, 5, None), 10: (256, 32, 5, None), 11: (360, 24, 3, None), 12: (360, 24, 3, None),
          13: (256, 32, 6, 4)}
D_BITS = {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 2, 7: 3, 8: 4, 9: 5, 10: 6, 11: 6, 12: 8, 13: 2}
D_FRAMES = {wid: ((4, 16, 64, 256) if wid <= 2 else (2, 8, 32, 128) if wid <= 4 else (1, 4, 16, 64))
            for wid in D_MODE}
D_IL = ("ultra-short", "short", "medium", "long")
W0_UNITS = (None, 40, 144, 576)  # WID 0: Walsh symbols per block
D_PREAMBLE = 4 * 32 + 3 * 18 * 32  # m110d_tx's default TLC and super-frames
WALSH = (((0, 0, 0, 0), (0, 4, 0, 4), (0, 0, 4, 4), (0, 4, 4, 0)),
         ((0, 0, 0, 0, 4, 4, 4, 4), (0, 4, 0, 4, 4, 0, 4, 0),
          (0, 0, 4, 4, 4, 4, 0, 0), (0, 4, 4, 0, 4, 0, 0, 4)))
# Appendix C: rate -> (bits per symbol, data points or None for QAM, free distance)
C_RATE = {"3200": (2, 4, 5), "4800": (3, 8, 5), "6400": (4, None, 5), "8000": (5, None, 5),
          "9600": (6, None, 5), "12800": (6, None, 1)}
C_FRAMES = {"US": 1, "VS": 3, "S": 9, "M": 18, "L": 36, "VL": 72}


class Unverifiable(Exception):
    """Why no judgement can be made."""


def srrc():
    t = np.arange(-8 * SPS, 8 * SPS + 1) / SPS
    a = 0.35
    with np.errstate(divide="ignore", invalid="ignore"):
        h = ((np.sin(np.pi * t * (1 - a)) + 4 * a * t * np.cos(np.pi * t * (1 + a)))
             / (np.pi * t * (1 - (4 * a * t) ** 2)))
    h[np.abs(t) < 1e-9] = 1 - a + 4 * a / np.pi
    edge = np.abs(np.abs(t) - 1 / (4 * a)) < 1e-9
    h[edge] = a / np.sqrt(2) * ((1 + 2 / np.pi) * np.sin(np.pi / (4 * a)) + (1 - 2 / np.pi) * np.cos(np.pi / (4 * a)))
    return h / np.sqrt(np.sum(h ** 2))


def baseband(x, fc):
    return fftconvolve(x * np.exp(-2j * np.pi * fc * np.arange(len(x)) / FS) * 2, srrc(), mode="same")


def read_wav(path):
    sr, x = wavfile.read(path)
    if x.ndim > 1:
        x = x[:, 0]
    x = x.astype(float) / (32768.0 if x.dtype == np.int16 else 1.0)
    if sr != FS:
        g = math.gcd(sr, FS)
        x = resample_poly(x, FS // g, sr // g)
    return x


def send(a, payload, work, interleaver=None):
    """The transmitter's audio for payload, at 9600 Hz."""
    b, w = os.path.join(work, "payload.bin"), os.path.join(work, "tx.wav")
    with open(b, "wb") as f:
        f.write(payload)
    if a.waveform == "110d":
        wid, il = a.mode.split()
        cmd = [a.tx, "--wid", wid[3:], "--interleaver", interleaver or il, "--in", b, "--rate", str(FS), "-o", w]
    else:
        cmd = [a.tx, "--mode", a.mode, "--in", b, "--out", w, "--pad-s", "0", "--variant", str(a.variant)]
    if a.no_eom:
        cmd.append("--no-eom")
    subprocess.run(cmd, check=True, capture_output=True, timeout=600)
    x = read_wav(w)
    os.remove(b)
    os.remove(w)
    return x


def c_layout(frames):
    """Appendix C symbols after the preamble: per frame 256 data and a 31-symbol probe, the 72nd
    frame's probe followed by the reinserted mode block (not after the last frame)."""
    known = []
    for f in range(1, frames + 1):
        known += [False] * 256 + [True] * (103 if f % 72 == 0 and f != frames else 31)
    return known


class Reference:
    """The sent symbols from the data on: s, known (bool), units (rows of symbol indices), the
    alternatives of each unit (symbol differences), blocks (per unit) and the code's smallest error."""

    def __init__(self, a, payload, work):
        x = baseband(send(a, payload, work), FC)
        if a.waveform == "110d":
            wid, il = a.mode.split()
            wid, il = int(wid[3:]), D_IL.index(il)
            sym = x[8 * SPS + SPS * np.arange((len(x) - 16 * SPS) // SPS)]
            if wid == 0:
                s = sym[D_PREAMBLE:]
                n = len(s) // 32
                if len(s) % 32 or n % W0_UNITS[il]:
                    raise Unverifiable("the re-encoded signal is not the expected length")
                self.points, self.dsym, per_block = None, 5, W0_UNITS[il]
                known = np.zeros(len(s), bool)
                self.units = np.arange(len(s)).reshape(n, 32)
            else:
                u, k, dfree, m = D_MODE[wid]
                frames = (len(sym) - D_PREAMBLE - k) // (u + k)
                if (len(sym) - D_PREAMBLE - k) % (u + k) or frames % D_FRAMES[wid][il]:
                    raise Unverifiable("the re-encoded signal is not the expected length")
                s = sym[D_PREAMBLE:]
                known = np.array([True] * k + ([False] * u + [True] * k) * frames)
                self.points, self.dsym = m, max(1, math.ceil(dfree / D_BITS[wid]))
                per_block = D_FRAMES[wid][il] * u
        else:
            rate = a.mode.rstrip("VSLMU")
            il = a.mode[len(rate):]
            bps, m, dfree = C_RATE[rate]
            fpb = C_FRAMES[il]
            sym = x[::SPS]
            frames = fpb
            while 287 + len(c_layout(frames + fpb)) <= len(sym):
                frames += fpb
            layout = c_layout(frames)
            total = 287 + len(layout)
            if not 0 <= len(sym) - total < 40:
                raise Unverifiable("the re-encoded signal is not the expected length")
            s = sym[184:total]  # from the mode block on
            known = np.array([True] * 103 + layout)
            self.points, self.dsym = m, max(1, math.ceil(dfree / bps))
            per_block = fpb * 256
        unit_scale = np.median(np.abs(s[known])) if known.any() else np.median(np.abs(s))
        self.s, self.known = s / unit_scale, known
        if a.mode.split()[0] != "WID0":
            self.units = np.flatnonzero(~known)[:, None]
        self.blocks = np.arange(len(self.units)) // per_block
        self.table = None
        if self.points is None and a.mode.split()[0] != "WID0":
            self.table = self.constellation(a, work, unit_scale)

    def constellation(self, a, work, scale):
        """The QAM points: the distinct data symbols of a long random transmission."""
        rnd = np.random.default_rng(7).integers(0, 256, 6000, dtype=np.uint8).tobytes()
        x = baseband(send(a, rnd, work, "long" if a.waveform == "110d" else None), FC)
        if a.waveform == "110d":
            wid = int(a.mode.split()[0][3:])
            u, k = D_MODE[wid][:2]
            sym = x[8 * SPS + SPS * np.arange((len(x) - 16 * SPS) // SPS)][D_PREAMBLE + k:]
            data = sym[:len(sym) // (u + k) * (u + k)].reshape(-1, u + k)[:, :u].ravel()
        else:
            data = x[::SPS][287:]
            data = data[:len(data) // 287 * 287]
            data = data.reshape(-1, 287)[:, :256].ravel()
        data = data[:40000] / scale
        bps = D_BITS[int(a.mode.split()[0][3:])] if a.waveform == "110d" else C_RATE[a.mode.rstrip("VSLMU")][0]
        pts = []
        for v in data[np.abs(data) > 0.02]:
            if not pts or np.min(np.abs(np.array(pts) - v)) > 0.04:
                pts.append(v)
                if len(pts) == 2 ** bps:
                    break
        return np.array(pts)

    def alternatives(self, first, end):
        """(candidates, units x width) symbol differences from the sent unit, units first to end."""
        s = self.s[self.units[first:end]]
        if self.table is not None:
            return self.table[:, None, None] - s[None]
        if self.points is not None:
            turn = np.exp(2j * np.pi * np.arange(1, self.points) / self.points)
            return (turn - 1)[:, None, None] * s[None]
        # WID 0: the other Walsh sequences of the set; the block's last symbol uses the other set
        last = np.zeros(len(self.units), bool)
        per = np.bincount(self.blocks)[0]
        last[per - 1::per] = True
        last = last[first:end]
        alts = []
        for w in (WALSH[0], WALSH[1]):
            seqs = {tuple((q - p) % 8 for p, q in zip(x, y)) for x in w for y in w if x != y}
            alts.append([np.tile(np.exp(1j * np.pi / 4 * np.array(q)), 32 // len(q)) for q in sorted(seqs)])
        width = max(len(v) for v in alts)
        turns = [np.array(v + [v[0]] * (width - len(v))) for v in alts]
        return np.where(last[None, :, None], turns[1][:, None, :] - 1, turns[0][:, None, :] - 1) * s[None]


def correlate(bb, s, lo, hi, k, size):
    """Correlation of the reference segment k with the audio for each lag of symbol 0 in [lo, hi)."""
    seg = s[k * size:(k + 1) * size]
    t = np.zeros((len(seg) - 1) * SPS + 1, complex)
    t[::SPS] = seg
    a = lo + k * size * SPS
    x = np.zeros(hi - lo + len(t) - 1, complex)
    i0, i1 = max(0, a), min(len(bb), a + len(x))
    if i1 > i0:
        x[i0 - a:i1 - a] = bb[i0:i1]
    return fftconvolve(x, np.conj(t[::-1]), mode="valid")


def align(x, ref, start, offset_hz):
    """(baseband audio, sample of symbol 0, samples per symbol, carrier Hz)."""
    n, size = len(ref.s), 256
    nseg = max(1, n // size)
    fc = FC + offset_hz
    lo, hi = int((start - 2.0) * FS), int((start + 20.0) * FS)
    lo, hi = max(lo, -64), max(min(hi, len(x) - (n - 1) * SPS + 256), max(lo, -64) + 64)
    for attempt in (0, 1):
        bb = baseband(x, fc)
        picks = np.unique(np.linspace(0, min(nseg, TRACK) - 1, min(nseg, 48)).astype(int))
        power = sum(np.abs(correlate(bb, ref.s, lo, hi, k, size)) ** 2 for k in picks)
        lag = lo + int(np.argmax(power))
        peaks, values = [], []
        for k in range(nseg):
            # a clock error walks the peak away over a long burst: search about the last ones found
            near = int(np.median(peaks[-16:])) if nseg > TRACK and k >= 16 else 0
            c = correlate(bb, ref.s, lag + near - 24, lag + near + 25, k, size)
            i = int(np.argmax(np.abs(c)))
            peaks.append(near + i - 24)
            values.append(c[i])
        values = np.array(values)
        if attempt == 0 and nseg > 1:
            step = np.angle(np.sum(values[1:] * np.conj(values[:-1])))
            fc += step / (2 * np.pi * size / BAUD)
    at = np.arange(len(peaks)) * size + size / 2
    peaks, w = np.array(peaks, float), np.abs(values)
    slope, icept = 0.0, float(np.median(peaks))
    if len(peaks) >= 4:
        for _ in range(5):
            slope, icept = np.polyfit(at, peaks, 1, w=w)
            r = np.abs(peaks - (slope * at + icept))
            w = np.abs(values) / np.maximum(r, 1.0) ** 2
        slope = float(np.clip(slope, -0.0012, 0.0012))
    return bb, lag + icept, SPS + slope, fc - FC


def slipped(bb, ref, at0, sps, first, last):
    """True when the symbols first..last of the reference fit the audio far better at another time."""
    size, power = 256, 0.0
    for k in range(first // size, last // size + 1):
        base = int(round(at0 + k * size * (sps - SPS)))
        power = power + np.abs(correlate(bb, ref.s, base - SLIP, base + SLIP + 1, k, size)) ** 2
    return bool(np.max(power) > ELSEWHERE * np.max(power[SLIP - 8:SLIP + 9]))


def clustered(which, units):
    """True when the far-off units `which` (sorted numbers in a block of `units`) lie too close
    together to be symbols spread over the block."""
    n = len(which)
    if n < 2:
        return False
    share = (which[-1] - which[0] + 1) / units
    return bool(share < CLUSTER_SPAN and n * share ** (n - 1) < CLUSTER)


def sample(bb, at):
    i = np.arange(len(bb))
    return np.interp(at, i, bb.real, left=0, right=0) + 1j * np.interp(at, i, bb.imag, left=0, right=0)


def design(s, pre, post):
    """Rows n: s[n - l] for l in [-pre, post]."""
    padded = np.concatenate([np.zeros(post, complex), s, np.zeros(pre, complex)])
    return np.stack([padded[post - l:post - l + len(s)] for l in range(-pre, post + 1)], 1)


def solve(a, y):
    g = a.conj().T @ a
    g[np.diag_indices_from(g)] += 1e-6 * np.real(np.trace(g)) / len(g) + 1e-9
    return np.linalg.solve(g, a.conj().T @ y)


def fit(xp, s, seg_from, seg_to, rows_ok, window):
    """Held-out fit of one segment: (num, g) for its symbols, the matched filter of the residual and
    the channel energy. rows_ok: the rows a fit may train on."""
    pre, post, n = PRE, POST, len(s)
    first, end = max(0, seg_from - pre), min(n, seg_to + post)
    w = window
    while True:
        lo, hi = max(0, seg_from - w), min(n, seg_to + w)
        train = np.arange(lo, hi)
        train = train[rows_ok[train] & ((train < first) | (train >= end))]
        if len(train) >= 3 * (pre + post + 1) or (lo == 0 and hi == n):
            break
        w *= 2
    if len(train) < pre + post + 1:
        raise Unverifiable("too few symbols to fit a channel")
    mid = (seg_from + seg_to) / 2
    st = DESIGN[train]
    a = np.hstack([st, st * ((train - mid) / w)[:, None]])
    h = solve(a, xp[:, train].T)
    taps = pre + post + 1
    rows = np.arange(first, end)
    tau = ((rows - mid) / w)[:, None]
    sr = DESIGN[rows]
    num = np.zeros(seg_to - seg_from, complex)
    g = np.zeros(seg_to - seg_from)
    for p in range(2):
        taps_at = h[:taps, p][None, :] + tau * h[taps:, p][None, :]
        e = xp[p, rows] - np.sum(sr * taps_at, 1)
        for j, l in enumerate(range(-pre, post + 1)):
            r = np.arange(seg_from, seg_to) + l - first
            ok = (r >= 0) & (r < len(rows))
            ok[ok] = rows_ok[rows[r[ok]]]
            num[ok] += np.conj(taps_at[r[ok], j]) * e[r[ok]]
            g[ok] += np.abs(taps_at[r[ok], j]) ** 2
    return num, g


DESIGN = None


def model(xp, ref):
    """Every symbol as received, held out: (z = y - s, g). The window is chosen by the known symbols."""
    global DESIGN
    s, n = ref.s, len(ref.s)
    DESIGN = design(s, PRE, POST)
    rows_ok = np.ones(n, bool)
    rows_ok[:POST], rows_ok[n - PRE:] = False, False  # their neighbours are not in the reference
    starts = list(range(0, n, SEG))
    window = 128
    if ref.known.any():
        probe = [i for i in starts if ref.known[i:i + SEG].any()]
        probe = probe[::max(1, len(probe) // 60)]
        best = None
        for w in WINDOWS:
            err = []
            for i in probe:
                j = min(n, i + SEG)
                num, g = fit(xp, s, i, j, rows_ok, w)
                k = ref.known[i:j] & (g > 0)
                err += list(np.abs(num[k] / g[k]) ** 2)
            score = np.median(err) if err else np.inf
            if best is None or score < best[0]:
                best = (score, w)
        window = best[1]
    num, g = np.zeros(n, complex), np.zeros(n)
    for i in starts:
        j = min(n, i + SEG)
        num[i:j], g[i:j] = fit(xp, s, i, j, rows_ok, window)
    g = np.maximum(g, 1e-12)
    return num / g, g


def noise(z, known):
    """Noise power at each symbol: the larger of what the known and the data symbols near it show."""
    p = np.abs(z) ** 2
    nu = np.zeros(len(z))
    for mask, size in ((known, 65), (~known, 65)):
        idx = np.flatnonzero(mask)
        if not len(idx):
            continue
        local = median_filter(p[idx], size=min(size, len(idx)), mode="nearest") / math.log(2)
        nu = np.maximum(nu, np.interp(np.arange(len(z)), idx, local))
    return nu + 1e-12


def judge(z, g, nu, units, alternatives):
    """Per unit: (far off, the odds that the nearest alternative would show had it been sent)."""
    far, pf = zip(*(judge_some(z, g, nu, units[i:i + CHUNK], alternatives(i, i + CHUNK))
                    for i in range(0, len(units), CHUNK)))
    return np.concatenate(far), np.concatenate(pf)


def judge_some(z, g, nu, units, alts):
    zz, gg, vv = z[units], g[units], nu[units]
    d2 = np.abs(alts) ** 2
    energy = np.sum(d2 * gg, -1)
    corr = np.sum(np.real(np.conj(alts) * zz) * gg, -1)
    var = np.sum(d2 * gg ** 2 * vv, -1) + 1e-30
    real = np.sum(d2, -1) > SAME
    far = np.any(real & (2 * corr > energy) & (corr ** 2 / var > TAU), 0)
    sep = np.min(np.where(real, energy ** 2 / var, np.inf), 0)
    return far, norm.sf((math.sqrt(TAU) - np.sqrt(sep)) * math.sqrt(2))


def known_only(xp, ref):
    """The fit on the known symbols alone: (share of known symbols decided right, per unit whether
    the data decide as sent). The data take no part, so gross mismatch shows whatever was decoded."""
    s, known, n = ref.s, ref.known, len(ref.s)
    pre, post = 2, 6
    st = design(s, pre, post)
    clean = np.all(design((~known).astype(complex), pre, post) == 0, 1)
    clean[:post], clean[n - pre:] = False, False
    edges = np.flatnonzero(np.diff(np.concatenate([[False], known, [False]]).astype(int)))
    runs = list(zip(edges[::2], edges[1::2]))
    if len(runs) < 4:
        return None
    z = np.zeros(n, complex)
    taps = pre + post + 1
    spacing = (runs[-1][0] - runs[0][0]) / (len(runs) - 1)

    def predict(j, a, b, skip, frames):
        near = [r for r in range(max(0, j - frames), min(len(runs), j + frames + 2)) if r != skip]
        rows = np.concatenate([np.arange(*runs[r]) for r in near])
        rows = rows[clean[rows]]
        if len(rows) < 2 * taps:
            return
        mid, scale = (a + b) / 2, frames * spacing
        tr = st[rows]
        h = solve(np.hstack([tr, tr * ((rows - mid) / scale)[:, None]]), xp[:, rows].T)
        at = np.arange(max(0, a - pre), min(n, b + post))
        tau = ((at - mid) / scale)[:, None]
        num, g = np.zeros(b - a, complex), np.zeros(b - a)
        for p in range(2):
            th = h[:taps, p][None, :] + tau * h[taps:, p][None, :]
            e = xp[p, at] - np.sum(st[at] * th, 1)
            for c, l in enumerate(range(-pre, post + 1)):
                r = np.arange(a, b) + l - at[0]
                ok = (r >= 0) & (r < len(at))
                num[ok] += np.conj(th[r[ok], c]) * e[r[ok]]
                g[ok] += np.abs(th[r[ok], c]) ** 2
        z[a:b] = num / np.maximum(g, 1e-12)

    best = None
    for frames in (2, 8):
        z[:] = 0
        for j, (a, b) in enumerate(runs):
            predict(j, a, b, j, frames)
            predict(j, b, runs[j + 1][0] if j + 1 < len(runs) else n, -1, frames)
        turns = np.exp(2j * np.pi * np.arange(1, 8) / 8)[None, :] * s[known][:, None] - s[known][:, None]
        probe = float(np.mean(np.all(np.abs(z[known][:, None] - turns) > np.abs(z[known])[:, None], 1)))
        if best is None or probe > best[0]:
            as_sent = []
            for i in range(0, len(ref.units), CHUNK):
                alts, zz = ref.alternatives(i, i + CHUNK), z[ref.units[i:i + CHUNK]]
                d2 = np.sum(np.abs(alts) ** 2, -1)
                favoured = 2 * np.sum(np.real(np.conj(alts) * zz), -1) > d2
                as_sent.append(~np.any((d2 > SAME) & favoured, 0))
            best = (probe, np.concatenate(as_sent))
    return best


def check(a, payload, work):
    ref = Reference(a, payload, work)
    x = read_wav(a.capture)
    x = np.concatenate([x, np.zeros(2048)])
    bb, at0, sps, offset = align(x, ref, a.start, a.offset_hz)
    n = len(ref.s)
    at = at0 + np.arange(n) * sps
    if at[0] < -SPS * 8 or at[-1] > len(x) - 2048 + SPS * 8:
        raise Unverifiable("the audio does not hold the whole re-encoded signal")
    xp = np.stack([sample(bb, at + p * SPS / 2) for p in range(2)])
    xp /= math.sqrt(np.mean(np.abs(xp) ** 2)) + 1e-30
    z, g = model(xp, ref)
    nu = noise(z, ref.known)
    far, pf = judge(z, g, nu, ref.units, ref.alternatives)
    # known symbols judged the same way, against the other 7 points of 8PSK
    kn = np.flatnonzero(ref.known)[:, None]
    far_known = np.zeros(0, bool)
    if len(kn):
        turns = (np.exp(2j * np.pi * np.arange(1, 8) / 8) - 1)[:, None, None] * ref.s[kn][None]
        far_known = judge(z, g, nu, kn, lambda i, j: turns[:, i:j])[0]
    gross = known_only(xp, ref) if ref.known.any() else None
    chance = 1.0 / (len(ref.table) if ref.table is not None else ref.points or 4)
    blocks, wrong, weak = [], [], []
    for b in range(int(ref.blocks[-1]) + 1):
        sel = ref.blocks == b
        lo, hi = ref.units[sel][0, 0], ref.units[sel][-1, -1]
        k = (kn[:, 0] >= lo - 64) & (kn[:, 0] <= hi + 64) if len(kn) else np.zeros(0, bool)
        nd, fd, npr, fp = int(sel.sum()), int(far[sel].sum()), int(k.sum()), int(far_known[k].sum())
        expected = (RHO * fp * nd / npr if npr else 0.0) + nd * math.exp(-TAU)
        p = float(poisson.sf(fd - 1, expected)) if fd else 1.0
        show = float(1 - (1 - np.mean(pf[sel])) ** ref.dsym)
        faded = float(np.mean(pf[sel] < 0.5))
        row = dict(block=b + 1, data=nd, far_data=fd, known=npr, far_known=fp, p=float(f"{p:.3g}"),
                   power=round(show, 4), weak=round(faded, 4))
        if fd:  # where they are: unit numbers in the block and their times in the audio
            which = np.flatnonzero(far[sel])[:32]
            row.update(far_at=[int(i) for i in which],
                       far_s=[round(float(at[ref.units[sel][i, 0]]) / FS, 3) for i in which],
                       block_s=[round(float(at[lo]) / FS, 3), round(float(at[hi]) / FS, 3)])
        agree = None
        if gross is not None:
            agree = float(np.mean(gross[1][sel]))
            row.update(probe_only=round(gross[0], 3), data_only=round(agree, 3))
        if p < ALPHA:
            if clustered(np.flatnonzero(far[sel]), nd):
                row.update(clustered=True, verdict="NOT VERIFIABLE")
            else:
                row["verdict"] = "NOT REAL"
        elif (agree is not None and ref.table is None and nd >= 100 and gross[0] >= GROSS_PROBE and show < POWER
              and agree < chance + GROSS_SHARE * (gross[0] - chance)):
            if slipped(bb, ref, at0, sps, lo, hi):
                row.update(slipped=True, verdict="NOT VERIFIABLE")
            else:
                row["verdict"] = "NOT REAL"
        elif fd == 0 and show >= POWER and faded <= WEAK_MAX:
            row["verdict"] = "real"
        else:
            row["verdict"] = "NOT VERIFIABLE"
        blocks.append(row)
        if row["verdict"] == "NOT REAL":
            wrong.append(b + 1)
        elif row["verdict"] != "real":
            weak.append(b + 1)
    # A signal that goes on past the re-encoded end was not all compared.
    end = int(at[-1]) + 24 * SPS
    after = bb[end:end + 512 * SPS]
    inside = np.mean(np.abs(bb[max(0, int(at[0])):int(at[-1])]) ** 2)
    goes_on = len(after) > 256 * SPS and np.mean(np.abs(after[:256 * SPS]) ** 2) > 0.5 * inside
    out = {"blocks": blocks, "offset_hz": round(offset, 2), "start_s": round(at0 / FS, 4)}
    if wrong:
        out.update(verdict="NOT REAL", why=f"data symbols do not fit in block {', '.join(map(str, wrong[:20]))}")
    elif weak:
        out.update(verdict="NOT VERIFIABLE",
                   why=f"a small error would not show in block {', '.join(map(str, weak[:20]))}")
    elif goes_on:
        out.update(verdict="NOT VERIFIABLE", why="the signal goes on past the re-encoded end")
    else:
        out.update(verdict="real", why="every block fits")
    return out


def parser():
    ap = argparse.ArgumentParser()
    ap.add_argument("capture")
    ap.add_argument("--waveform", choices=("110d", "appc"), required=True)
    ap.add_argument("--mode", required=True)
    ap.add_argument("--bytes", required=True)
    ap.add_argument("--tx", required=True)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--offset-hz", type=float, default=0.0)
    ap.add_argument("--no-eom", action="store_true")
    ap.add_argument("--variant", type=int, default=0)
    ap.add_argument("--work", default=None)
    return ap


def main():
    a = parser().parse_args()
    with open(a.bytes, "rb") as f:
        payload = f.read()
    with tempfile.TemporaryDirectory(prefix="reencode.", dir=a.work) as work:
        try:
            out = check(a, payload, work)
        except Unverifiable as e:
            out = {"verdict": "NOT VERIFIABLE", "why": str(e), "blocks": []}
    out.update(exit=0, report_bytes=len(payload), report_sha256_prefix=hashlib.sha256(payload).hexdigest()[:12])
    print(json.dumps(out))


if __name__ == "__main__":
    sys.exit(main())
