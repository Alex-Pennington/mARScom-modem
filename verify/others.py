#!/usr/bin/env python3
"""Scratch: peak of m110d_tx and appc_tx output, taken as gale-key takes it (report only)."""
import subprocess, sys, wave
import numpy as np
d_tx, c_tx, work = sys.argv[1:4]


def level(path):
    with wave.open(path, "rb") as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)
    return round(20 * np.log10(np.abs(x).max() / 32767.0), 3), int((np.abs(x) >= 32767).sum())


open(work + "/p.bin", "wb").write(np.random.default_rng(6).integers(0, 256, 8000, dtype=np.uint8).tobytes())
open(work + "/s.bin", "wb").write(np.random.default_rng(7).integers(0, 256, 200, dtype=np.uint8).tobytes())
res = []
for wid in range(14):
    for il in ("us", "s", "m", "l"):
        if wid == 0 and il == "us":
            continue
        for f in ("s.bin", "p.bin"):
            if wid <= 1 and f == "p.bin":
                f = "s.bin"
            subprocess.run([d_tx, "--wid", str(wid), "--interleaver", il, "--in", f"{work}/{f}", "-o", work + "/o.wav"], check=True, capture_output=True)
            res.append(level(work + "/o.wav")[0])
print(f"OTHER m110d_tx runs={len(res)} peak {min(res)} .. {max(res)} dBFS over(-5.98)={sum(p > -5.98 for p in res)}")
for rate in (3200, 4800, 6400, 8000, 9600, 12800):
    worst = []
    for il in ("US", "VS", "S", "M", "L", "VL"):
        if rate == 12800 and il != "US":
            continue
        for n, seed in ((200, 1), (200, 2), (8000, 3), (8000, 4)):
            subprocess.run([c_tx, "--mode", f"{rate}{il}", "--random", str(n), "--seed", str(seed), "--out", work + "/o.wav"], check=True, capture_output=True)
            worst.append(level(work + "/o.wav") + (il, n))
    pk = [w[0] for w in worst]
    print(f"OTHER appc_tx {rate} runs={len(pk)} peak {min(pk)} .. {max(pk)} dBFS over(-5.98)={sum(p > -5.98 for p in pk)} clipped_samples_max={max(w[1] for w in worst)}")
