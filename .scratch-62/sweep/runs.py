#!/usr/bin/env python3
"""runs.py SET: the sweep's commands, one a line. SET: train, test, accept, short.
OLD and NEW are build directories (build.sh) of d21093e and of this branch; OUT holds the counts."""
import sys
P = "python3 .scratch-62/sweep/one.py"
OFF = {"9600": 5, "8000": 8, "6400": 7, "4800": 6, "3200": 5}
def one(row, seed, off, secs, who, path="file"):
    print(f"{P} {row} {seed} {off} {secs} ${who} {who.lower()} $OUT" + (" stream" if path == "stream" else ""))
def pair(*a, **k):
    for who in ("OLD", "NEW"): one(*a, who, **k)
s = sys.argv[1]
if s in ("train", "test"):
    a = 301 if s == "train" else 321
    for r, o in OFF.items():
        for seed in range(a, a + (20 if r == "9600" and s == "test" else 10)): pair(r, seed, o, 300)
elif s == "accept":
    for row, seed, secs, paths in [
        ("110D-C-9600VL-poor", 113, 1200, "fs"), ("110D-C-9600VL-poor", 101, 1200, "s"), ("110D-C-9600VL-poor", 102, 1200, "s"),
        ("110D-C-8000VL-poor", 113, 1200, "s"), ("110B-C-9600VL-poor", 113, 1200, "s"), ("110D-C-3200VL-poor", 104, 1200, "fs"),
        ("110B-C-9600VL-doppler-sweep", 1, 600, "fs"), ("110B-C-9600VL-doppler-shift-p75", 1, 600, "fs"),
        ("110B-C-3200VL-poor", 105, 1200, "f"),
        ("110D-C-9600VL-doppler-shift-m75", 1, 600, "f"), ("110D-C-9600VL-doppler-sweep", 1, 600, "f"),
        ("110D-C-6400VL-poor", 102, 1200, "f"), ("110D-C-4800VL-poor", 102, 1200, "f"),
        *[(f"110D-C-{r}VL-awgn", 102, 600, "f") for r in OFF]]:
        for p in paths: pair(row, seed, 0, secs, path="stream" if p == "s" else "file")
elif s == "short":  # static2: two paths 1 ms apart, frozen. A trial is 30 s or more; 'exact' of 10 is the score
    for mode, nbytes, snrs in [("9600S", 36000, {"poor": 28, "static2": 31, "awgn": 24}), ("6400S", 24000, {"poor": 20, "static2": 23, "awgn": 17}),
                               ("4800M", 18000, {"poor": 17, "static2": 19, "awgn": 14}), ("9600VL", 72000, {"static2": 31}), ("4800VL", 36000, {"static2": 19})]:
        for ch, snr in snrs.items():
            for who in ("OLD", "NEW"):
                print(f"${who}/appc_sim --modes {mode} --channels {ch} --snr {snr} --trials 10 --bytes {nbytes} --threads 1 --seed 5000 > $OUT/{mode}_{ch}_{who.lower()}.json")
