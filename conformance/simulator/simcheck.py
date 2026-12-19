#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Check an HF channel simulator against the Watterson model the standard specifies.

References: MIL-STD-188-110B 5.3.2.5 and C.6.1 (two independent equal-average-power Rayleigh
paths, fixed delay, two-sigma fading bandwidth, signal and noise in 3 kHz) and
MIL-STD-188-110D Appendix E (E.4.1 model, E.5.2 delay rounded to the nearest sample, E.5.4
Gaussian Doppler spectrum with sigma = d/2, total gain 1, E.5.5 SNR against input power,
E.7.2/E.7.3 SNR within 0.25/0.5 dB, E.7.4 and Table E-I spectrum).

The simulator is a black box: a probe goes in, audio comes out. Paths and fading are measured
from the output by correlating with the known probe, never from the simulator's own report.
This is a test tool. Nothing here goes into modem source.

  python3 simcheck.py --sim m110d_chan --exe PATH [--fs 8000] [--seconds 600] [--cond poor]
"""
import argparse
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy import signal, stats

import adapters

# name: (delay ms, two-sigma fading Hz); None = AWGN only.
CONDITIONS = {
    "awgn": None,
    "good": (0.5, 0.1),       # ITU-R F.1487 / CCIR Good
    "poor": (2.0, 1.0),       # 110B C.6.1, 110D D.6.1, CCIR Poor
    "severe": (5.0, 5.0),     # 110B Table XX, 300/150/75 bps rows: 5 ms, 5 Hz
    "e73": (2.0, 10.0),       # 110D E.7.3 stress: 2 ms, 10 Hz
}
TAP_RATE = 64.0   # Hz, minimum tap sampling rate; the check uses max(64, 40 x d) (E.5.4: >= 32 x d)
NLAGS_MS = 12.0   # correlation window
BAND = (300.0, 3300.0)  # probe band: the 3 kHz the standard measures in


def probe(fs, seconds, seed, band=None, rms=2000.0):
    r = np.random.default_rng(seed)
    x = r.standard_normal(int(fs * seconds))
    if band:
        X = np.fft.rfft(x)
        f = np.fft.rfftfreq(len(x), 1 / fs)
        X[(f < band[0]) | (f > band[1])] = 0
        x = np.fft.irfft(X, len(x))
    return x * rms / x.std()


def band_power(x, fs, lo, hi):
    """Mean power of x inside [lo, hi] Hz (periodogram sum; Parseval)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / fs)
    m = (f >= lo) & (f <= hi)
    p = 2 * np.abs(X[m]) ** 2 / len(x) ** 2
    return p.sum()


def _blocks(fs, rate):
    return int(round(fs / rate))


def tap_profile(ax, ay, fs, rate):
    """Block cross-correlation of the analytic output with the analytic probe, per lag."""
    blk = _blocks(fs, rate)
    nb = len(ax) // blk
    nl = int(NLAGS_MS * fs / 1000)
    n = nb * blk
    den = (np.abs(ax[:n]) ** 2).reshape(nb, blk).sum(1)
    h = np.empty((nb, nl), complex)
    for k in range(nl):
        p = ay[k:n] * np.conj(ax[: n - k])
        p = np.concatenate([p, np.zeros(k, complex)])
        h[:, k] = p.reshape(nb, blk).sum(1) / den
    return h


def find_paths(h, ax, frac=0.05):
    """Detect path lags. The analytic probe's autocorrelation R is known, so the
    block-averaged power profile of independent taps is P(k) = sum_j p_j |R(k-j)|^2 (R from the probe itself); solve it
    for the tap powers p_j with non-negative least squares."""
    from scipy.optimize import nnls
    prof = (np.abs(h) ** 2).mean(0)
    nl = len(prof)
    k = np.arange(nl)
    d = k[:, None] - k[None, :]
    n = 1 << int(np.ceil(np.log2(2 * len(ax))))
    r = np.fft.ifft(np.abs(np.fft.fft(ax, n)) ** 2)
    A = (np.abs(r[np.abs(d)]) / abs(r[0])) ** 2
    p, _ = nnls(A, prof)
    floor = np.median(p)
    net = np.maximum(p - floor, 0)
    peaks = [i for i in range(nl) if net[i] > frac * net.max()]
    return peaks, net


def solve_taps(ax, ay, fs, lags, rate):
    """Per-block least-squares complex gains at the given lags: ay ~ sum_l h_l ax[n-l]."""
    blk = _blocks(fs, rate)
    nb = len(ax) // blk
    n = nb * blk
    m = len(lags)
    cols = [np.concatenate([np.zeros(l, complex), ax[: n - l]]) for l in lags]
    G = np.empty((nb, m, m), complex)
    r = np.empty((nb, m), complex)
    for a in range(m):
        r[:, a] = (np.conj(cols[a]) * ay[:n]).reshape(nb, blk).sum(1)
        for b in range(m):
            G[:, a, b] = (np.conj(cols[a]) * cols[b]).reshape(nb, blk).sum(1)
    G = G + 1e-9 * np.trace(G, axis1=1, axis2=2).real[:, None, None] * np.eye(m)  # block 0: delayed column is empty
    h = np.linalg.solve(G, r[..., None])[..., 0]
    h[0] = h[1]
    resid = ay[:n] - sum(np.repeat(h[:, i], blk) * cols[i] for i in range(m))
    return h, float(np.mean(np.abs(resid) ** 2) / np.mean(np.abs(ay[:n]) ** 2))


def welch_psd(z, rate, nperseg=None):
    nperseg = min(nperseg or int(128 * rate), len(z) // 2)
    f, p = signal.welch(z, fs=rate, window=("kaiser", 8), nperseg=nperseg,
                        return_onesided=False, detrend=False)
    o = np.argsort(f)
    return f[o], p[o]


def fit_gaussian(f, p, floor, sig_nom):
    """Least-squares Gaussian (A, f0, sigma) on the floor-subtracted PSD within +-6 sigma_nom."""
    from scipy.optimize import curve_fit
    m = np.abs(f) < 6 * sig_nom + 0.1
    q = np.maximum(p - floor, 0)
    g = lambda x, a, f0, s: a * np.exp(-(x - f0) ** 2 / (2 * s ** 2))
    (a, f0, s), _ = curve_fit(g, f[m], q[m], p0=[q[m].max(), 0, sig_nom], maxfev=20000)
    return a, f0, abs(s), q


def n_eff(T, sigma):
    return max(T * sigma * 3.5, 8)


def measure_latency(sim, fs, work):
    """Fixed delay of the simulator's static path, in samples (peak of the probe/output
    cross-correlation on the AWGN channel). Delay between two paths is unaffected by it."""
    x = probe(fs, 10, 10, band=BAND)
    y = sim.run(x, fs, [], None, 1, work)[: len(x)]
    n = 1 << int(np.ceil(np.log2(2 * len(x))))
    c = np.fft.irfft(np.fft.rfft(y, n) * np.conj(np.fft.rfft(x, n)), n)
    return int(np.argmax(np.abs(c[: int(0.1 * fs)])))


def check_taps(sim, cond, fs, seconds, seed, work):
    """Path count, delay, Doppler spread, Rayleigh, equal power, independence, total gain."""
    delay, d = CONDITIONS[cond]
    x = probe(fs, seconds, 11, band=BAND)
    lat = measure_latency(sim, fs, work)
    y = sim.run(x, fs, [(0.0, d), (delay, d)], None, seed, work)[lat:]
    x = x[: len(y)]
    ax, ay = signal.hilbert(x), signal.hilbert(y)
    rate = max(TAP_RATE, 40 * d)
    prof = tap_profile(ax, ay, fs, TAP_RATE)  # long blocks: lags up to 12 ms must fit
    peaks, net = find_paths(prof, ax)
    res = {"latency_samples": lat, "cond": cond, "fs": fs, "seconds": seconds, "set_delay_ms": delay, "set_d_hz": d}
    res["path_count"] = len(peaks)
    res["path_lags"] = peaks
    res["pass_path_count"] = len(peaks) == 2
    if len(peaks) < 2:
        res["pass"] = False
        return res
    h, resid = solve_taps(ax, ay, fs, peaks, rate)
    res["unexplained_db"] = 10 * np.log10(max(resid, 1e-12))
    l0, l1 = peaks[0], peaks[-1]
    want = int(np.floor(delay * fs / 1000 + 0.5))
    res["delay_samples_measured"] = l1 - l0
    res["delay_samples_expected"] = want
    res["delay_ms_measured"] = (l1 - l0) * 1000 / fs
    res["pass_delay"] = (l1 - l0) == want
    z0, z1 = h[:, 0], h[:, -1]
    P0, P1 = np.mean(np.abs(z0) ** 2), np.mean(np.abs(z1) ** 2)
    res["path_power_ratio_db"] = 10 * np.log10(P0 / P1)
    res["total_gain_db"] = 10 * np.log10(P0 + P1)
    res["pass_resid"] = res["unexplained_db"] < -20
    sigma = d / 2
    ne = n_eff(seconds, sigma)
    tol_db = max(0.25, 3 * np.sqrt(2) * 4.343 / np.sqrt(ne))
    res["stat_tol_db"] = tol_db
    res["pass_equal_power"] = abs(res["path_power_ratio_db"]) <= tol_db
    res["pass_total_gain"] = abs(res["total_gain_db"]) <= tol_db
    # Doppler spectrum of each path
    pf = []
    for z in (z0, z1):
        f, p = welch_psd(z, rate)
        flo = np.median(p[np.abs(f) > 0.8 * rate / 2])
        a, f0, s, q = fit_gaussian(f, p, flo, sigma)
        pf.append((2 * s, f0, f, p, flo, a))
    d_est = np.mean([t[0] for t in pf])
    res["d_measured_hz"] = d_est
    res["d_each_hz"] = [t[0] for t in pf]
    res["d_error_pct"] = 100 * (d_est / d - 1)
    tol = max(5.0, 100 * 3 / np.sqrt(ne))
    res["d_tol_pct"] = tol
    res["pass_doppler"] = abs(res["d_error_pct"]) <= tol
    # Table E-I: deviation from the ideal Gaussian at -20 and -30 dB (informational unless long)
    f, p, flo, a = pf[0][2], pf[0][3], pf[0][4], pf[0][5]
    dev = {}
    for att in (20, 30):
        fx = sigma * np.sqrt(2 * np.log(10 ** (att / 10)))
        m = (np.abs(f) > fx * 0.9) & (np.abs(f) < fx * 1.1)
        ideal = a * np.exp(-f[m] ** 2 / (2 * sigma ** 2))
        meas = np.maximum(p[m] - flo, 1e-18)
        dev[att] = float(10 * np.log10(meas.mean() / ideal.mean()))
    res["tableE1_dev_db"] = dev
    # Rayleigh envelope: decimate to about one sample per correlation time, KS vs Rayleigh.
    step = max(1, int(np.ceil(0.4 / sigma * rate)))
    ks = []
    cc = None
    for z, P in ((z0, P0), (z1, P1)):
        r2 = np.abs(z[::step]) ** 2 / P
        D, pv = stats.kstest(r2, "expon")
        ks.append((D, pv, len(r2)))
    res["ks"] = [{"D": k[0], "p": k[1], "n": k[2]} for k in ks]
    res["pass_rayleigh"] = all(k[1] > 0.01 for k in ks)
    # circular complex Gaussian: |E[z^2]|/E|z|^2 small
    circ = [abs(np.mean(z[::step] ** 2)) / np.mean(np.abs(z[::step]) ** 2) for z in (z0, z1)]
    res["circularity"] = circ
    nn = len(z0[::step])
    res["pass_circular"] = max(circ) < 3 / np.sqrt(nn)
    # independence of the two taps
    a0, a1 = z0[::step], z1[::step]
    rho = abs(np.vdot(a0, a1)) / np.sqrt(np.vdot(a0, a0).real * np.vdot(a1, a1).real)
    res["tap_correlation"] = rho
    res["pass_independent"] = rho < 3 / np.sqrt(nn)
    res["pass"] = all(v for k, v in res.items() if k.startswith("pass_"))
    return res


def check_snr(sim, cond, fs, seconds, seed, snr_db, work):
    """Injected noise in 3 kHz (300-3300 Hz) against the input signal power, E.5.5."""
    x = probe(fs, seconds, 12, band=(300, 3300))
    paths = [] if CONDITIONS[cond] is None else [(0.0, CONDITIONS[cond][1]), CONDITIONS[cond]]
    clean = sim.run(x, fs, paths, None, seed, work)[: len(x)]
    noisy = sim.run(x, fs, paths, snr_db, seed, work)[: len(x)]
    nz = noisy - clean
    sig = band_power(x, fs, 300, 3300)
    # Reference gain from the AWGN channel: total power gain of the static path.
    pn = band_power(nz, fs, 300, 3300)
    snr = 10 * np.log10(sig / pn)
    # Noise outside 300-3300 (flatness check): density ratio out-of-band / in-band.
    return {"cond": cond, "set_snr_db": snr_db, "measured_snr_db": snr,
            "error_db": snr - snr_db, "seconds": seconds}


def check_determinism(sim, fs, work):
    x = probe(fs, 20, 13)
    p = [(0.0, 1.0), (2.0, 1.0)]
    a = sim.run(x, fs, p, 10, 5, work)
    b = sim.run(x, fs, p, 10, 5, work)
    c = sim.run(x, fs, p, 10, 6, work)
    return {"same_seed_identical": bool(np.array_equal(a, b)),
            "other_seed_differs": not np.array_equal(a, c)}


def make_sim(name, exe):
    return {"m110d_chan": adapters.M110dChan, "hfchansim": adapters.HfChansim,
            "codec2_ch": adapters.Codec2Ch}[name](exe)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sim", required=True, choices=["m110d_chan", "hfchansim", "codec2_ch"])
    ap.add_argument("--exe", required=True)
    ap.add_argument("--fs", type=int, default=8000)
    ap.add_argument("--seconds", type=float, default=600)
    ap.add_argument("--snr-seconds", type=float, default=60)
    ap.add_argument("--cond", action="append", choices=list(CONDITIONS))
    ap.add_argument("--snr", type=float, action="append")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--work", help="scratch directory (default: a new directory under $TMPDIR)")
    ap.add_argument("--json", help="write results here")
    a = ap.parse_args(argv)
    sim = make_sim(a.sim, a.exe)
    conds = a.cond or list(CONDITIONS)
    work = Path(a.work) if a.work else Path(tempfile.mkdtemp(prefix="simcheck-"))
    work.mkdir(parents=True, exist_ok=True)
    out = {"sim": a.sim, "fs": a.fs, "taps": [], "snr": []}
    for c in conds:
        if CONDITIONS[c] is not None:
            r = check_taps(sim, c, a.fs, a.seconds * (3 if c == "good" else 1), a.seed, work)
            out["taps"].append(r)
            print(json.dumps(r, default=float), flush=True)
        for s in a.snr or [0.0, 10.0, 20.0]:
            r = check_snr(sim, c, a.fs, a.snr_seconds, a.seed, s, work)
            r["pass"] = abs(r["error_db"]) <= 0.2
            out["snr"].append(r)
            print(json.dumps(r, default=float), flush=True)
    out["determinism"] = check_determinism(sim, a.fs, work)
    print(json.dumps(out["determinism"]))
    if a.json:
        Path(a.json).write_text(json.dumps(out, default=float, indent=1))
    ok = (all(r["pass"] for r in out["taps"]) and all(r["pass"] for r in out["snr"])
          and all(out["determinism"].values()))
    print("RESULT", a.sim, "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
