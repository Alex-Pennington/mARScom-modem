#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Static and numerical analysis of the IONOS HF simulator's fading-tap generator.

IONOS (MARS library, 03_HARDWARE/HF_SIMULATOR/HFSimulator-master, MIT) is Teensy 4 firmware on
the PJRC Audio library. It cannot run on this host, so the full check cannot be applied to it.
This script reads the firmware source (path given on the command line; nothing is copied) and
reproduces, line for line, the tap generator QuadGauss12FIR128 (lines ~599-670): two Gaussian
numbers per tap by the polar method, a 128-tap FIR (gaus_fir_coeffs), one new tap every
1/(64 d) s. It then measures that generator the way simcheck.py measures a simulator's taps.

  python3 ionos_taps.py HFSim_BFD_2_03.ino [--d 1.0] [--seconds 3600]
"""
import argparse
import re

import numpy as np
from scipy import signal, stats


def read_coeffs(ino):
    txt = open(ino, encoding="utf-8", errors="replace").read()
    m = re.search(r"gaus_fir_coeffs\[128\]\s*\{(.*?)\};", txt, re.S)
    vals = re.findall(r"[-+]?\d+\.?\d*(?:E[-+]?\d+)?", m.group(1))
    h = np.array([float(v) for v in vals])
    assert len(h) == 128, len(h)
    return h


def polar_draw(rng, n, reject_low=True):
    """Lines 612-626: u,v = 0.00001*random(-100000,100001); accept 0.1 <= s < 1 (the firmware's
    test; the textbook polar method accepts 0 < s < 1); out = u*sqrt(-2 ln s)/sqrt(s) * STD."""
    out = np.empty((n, 2))
    k = 0
    lo = 0.1 if reject_low else 0.0
    while k < n:
        m = 2 * (n - k) + 16
        u = 1e-5 * rng.integers(-100000, 100001, m)
        v = 1e-5 * rng.integers(-100000, 100001, m)
        s = u * u + v * v
        ok = (s < 1.0) & (s >= lo) & (s > 0)
        u, v, s = u[ok], v[ok], s[ok]
        r = np.sqrt(-2 * np.log(s)) / np.sqrt(s)
        g = np.stack([u * r, v * r], 1)[: n - k]
        out[k:k + len(g)] = g
        k += len(g)
    return out


def tap_series(h, n, seed, std=4.0, reject_low=True):
    rng = np.random.default_rng(seed)
    w = polar_draw(rng, n + 127, reject_low) * std
    z = signal.lfilter(h, 1, w[:, 0]) + 1j * signal.lfilter(h, 1, w[:, 1])
    return z[127:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ino")
    ap.add_argument("--d", type=float, default=1.0, help="set two-sigma fading bandwidth, Hz")
    ap.add_argument("--seconds", type=float, default=3600)
    a = ap.parse_args()
    h = read_coeffs(a.ino)
    rate = 64.0 * a.d  # firmware: one tap per 1/(64 d) s
    n = int(a.seconds * rate)
    print(f"FIR: sum h = {h.sum():.4f}, sum h^2 = {np.sum(h * h):.5f}")
    # Frequency response of the FIR in units of d (fs = 64 d): power at f = d, 2d, 3d
    w, H = signal.freqz(h, worN=4096, fs=64.0)
    P = np.abs(H) ** 2
    P /= P.max()
    f_pk = w[np.argmax(P)]
    print(f"FIR power peak at {f_pk:.4f} d")
    for att in (20, 30):  # Table E-I points: where the ideal Gaussian is 20 and 30 dB down
        fx = 0.5 * np.sqrt(2 * np.log(10 ** (att / 10)))
        print(f"  Table E-I point -{att} dB at f={fx:.3f} d: FIR deviation {10*np.log10(np.interp(fx, w, P)) + att:+.2f} dB"
              f" (limit {'1.5' if att == 20 else '2.0'})")
    for fx in (0.5, 1.0, 1.5, 2.0):
        ideal = np.exp(-fx ** 2 / (2 * 0.25))  # sigma = d/2 = 0.5 d
        meas = np.interp(fx, w, P)
        print(f"  f={fx:.1f} d: FIR power {10*np.log10(meas):7.2f} dB, ideal Gaussian sigma=d/2 {10*np.log10(ideal):7.2f} dB")
    # sigma from the FIR power spectrum (second moment)
    m = w < 8
    sig = np.sqrt(np.sum(P[m] * w[m] ** 2) / np.sum(P[m]))
    print(f"FIR power-spectrum RMS width (one-sided) {sig:.4f} d  (standard: sigma = 0.5 d)")
    for rej in (True, False):
        z = tap_series(h, n, 7, reject_low=rej)
        z = z[int(10 * rate):]  # drop the FIR transient
        p = np.mean(np.abs(z) ** 2)
        step = max(1, int(round(0.4 / (a.d / 2) * rate)))
        r2 = np.abs(z[::step]) ** 2 / p
        D, pv = stats.kstest(r2, "expon")
        f, ps = signal.welch(z, fs=rate, window=("kaiser", 8), nperseg=min(len(z) // 4, int(128 * rate)),
                             return_onesided=False)
        o = np.argsort(f)
        f, ps = f[o], ps[o]
        sg = np.sqrt(np.sum(ps * f ** 2) / np.sum(ps))
        print(f"polar reject s<0.1 = {rej}: mean |tap|^2 = {p:.3f}; Doppler 2*sigma = {2*sg/a.d:.3f} d; "
              f"envelope vs Rayleigh KS D={D:.3f} p={pv:.3g} (n={len(r2)})")
    # The white input alone
    for rej in (True, False):
        w = polar_draw(np.random.default_rng(3), 200000, rej)
        print(f"polar draws, reject s<0.1 = {rej}: var={w.var():.4f} (unit-variance Gaussian expected 1.0), "
              f"max|x|={np.abs(w).max():.2f}, excess kurtosis={stats.kurtosis(w.ravel()):.3f}")


if __name__ == "__main__":
    main()
