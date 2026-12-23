# SPDX-License-Identifier: GPL-3.0-or-later
"""Command-line adapters: run one candidate simulator on a probe and return its output.

Every adapter has the same call: run(x, fs, paths, snr_db, seed, work) -> y
  x       float array, int16 units (the probe)
  paths   list of (delay_ms, fading_2sigma_hz); [] = one static path (AWGN channel)
  snr_db  None = no noise; else SNR in 3 kHz against the input signal power
  work    scratch directory (a Path)
y is returned in the input's units, with any gain the tool reports undone.
Test tool only. Nothing here is linked into the modem.
"""
import re
import subprocess
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import firwin2, resample_poly


def _i16(x):
    return np.clip(np.round(x), -32768, 32767).astype("<i2")


class M110dChan:
    """third_party/m110-modem/m110d_chan (MIL-STD-188-110D Appendix E)."""
    name = "m110d_chan"

    def __init__(self, exe):
        self.exe = str(exe)

    def run(self, x, fs, paths, snr_db, seed, work):
        i, o = work / "in.wav", work / "out.wav"
        wavfile.write(i, fs, _i16(x))
        cmd = [self.exe, "--seed", str(seed)]
        if snr_db is not None:
            cmd += ["--snr", str(snr_db), "--noise-bw", "3000"]
        if not paths:
            cmd += ["--preset", "awgn"]
        for d, f in paths:
            cmd += ["--path", f"{d}:0:{f}"]
        r = subprocess.run(cmd + [str(i), str(o)], capture_output=True, text=True, check=True)
        g = float(re.search(r"out_gain_db=(\S+)", r.stdout).group(1))
        _, y = wavfile.read(o)
        return y.astype(float) / 10 ** (g / 20)


class HfChansim:
    """third_party/m110-modem/hfchansim (110A-era Watterson model)."""
    name = "hfchansim"

    def __init__(self, exe):
        self.exe = str(exe)

    def run(self, x, fs, paths, snr_db, seed, work):
        i, o = work / "in.pcm", work / "out.pcm"
        _i16(x).tofile(i)
        cmd = [self.exe, str(i), str(o), "--sample-rate", str(fs), "--seed", str(seed)]
        if paths:
            assert len(paths) == 2 and paths[0][0] == 0 and paths[0][1] == paths[1][1]
            cmd += ["--model", "watterson", "--doppler", str(paths[1][1]), "--delay", str(paths[1][0])]
        if snr_db is not None:
            cmd += ["--snr", str(snr_db)]
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        return np.fromfile(o, dtype="<i2").astype(float)


def codec2_fading_file(path, fs, d_hz, n, seed):
    """Python port of codec2 octave/doppler_spread.m and ch_fading.m (Octave is not installed).

    Writes the float32 file that `ch` reads: 4 gain floats, then per sample the two paths'
    complex fading gains. 101 taps instead of Octave's 100 (scipy firwin2 needs an odd length
    for non-zero gain at Nyquist)."""
    rng = np.random.default_rng(seed)

    def spread():
        sigma = d_hz / 2
        low = int(np.ceil(10 * d_hz))
        ntaps = 100
        nlow = int(np.ceil(n * low / fs + ntaps))
        xs = np.arange(0, low / 2 + 1e-9, low / 100)
        y = np.exp(-xs ** 2 / (2 * sigma ** 2)) / (sigma * np.sqrt(2 * np.pi))
        b = firwin2(ntaps + 1, xs / (low / 2), np.sqrt(y))
        w = rng.standard_normal(nlow) + 1j * rng.standard_normal(nlow)
        s = np.convolve(w, b)[:nlow][ntaps:]
        g = np.gcd(int(fs), low)
        return resample_poly(s, int(fs) // g, low // g)

    s1, s2 = spread(), spread()
    n = min(n, len(s1), len(s2))
    gain = 1 / np.sqrt(s1.var() + s2.var())
    out = np.zeros(4 * (n + 1), dtype="<f4")
    out[:4] = gain
    out[4::4], out[5::4], out[6::4], out[7::4] = s1.real[:n], s1.imag[:n], s2.real[:n], s2.imag[:n]
    out.tofile(path)


class Codec2Ch:
    """drowe67/codec2 src/ch.c, with fading files made by the port above."""
    name = "codec2_ch"

    def __init__(self, exe):
        self.exe = str(exe)

    def _no_for(self, snr_db, x, fs, work, extra):
        # ch states noise as a density (--No) and prints its own SNR3k. Calibrate the density to
        # the tool's own readout; the check then measures the SNR independently.
        no = -60.0
        for _ in range(3):
            r = self._call(x, fs, work, extra, no)
            claimed = float(re.search(r"SNR3k\(dB\):\s*(\S+)", r.stderr).group(1))
            no += claimed - snr_db
        return no

    def _call(self, x, fs, work, extra, no):
        i, o = work / "in.raw", work / "out.raw"
        _i16(x).tofile(i)
        cmd = [self.exe, str(i), str(o), "--Fs", str(fs), "--ssbfilt", "0", "--No", str(no)] + extra
        return subprocess.run(cmd, capture_output=True, text=True, check=True)

    def run(self, x, fs, paths, snr_db, seed, work):
        n = (len(x) // 160) * 160
        x = x[:n]
        extra = []
        if paths:
            assert len(paths) == 2 and paths[0][0] == 0 and paths[0][1] == paths[1][1]
            codec2_fading_file(work / "fast_fading_samples.float", fs, paths[1][1], n, seed)
            extra = ["--mpp", "--fading_dir", str(work), "--multipath_delay", str(paths[1][0])]
        no = -200.0 if snr_db is None else self._no_for(snr_db, x, fs, work, extra)
        self._call(x, fs, work, extra, no)
        y = np.fromfile(work / "out.raw", dtype="<i2").astype(float)
        return np.concatenate([y, np.zeros(len(x) - len(y))])
