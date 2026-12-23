#!/usr/bin/env python3
"""build/errs.py SENT GOT [BLOCKBITS]: bit errors, sha256, where they fall."""
import sys, hashlib
import numpy as np
s = np.frombuffer(open(sys.argv[1], "rb").read(), np.uint8)
g = np.frombuffer(open(sys.argv[2], "rb").read(), np.uint8)
n = min(len(s), len(g))
x = np.unpackbits(s[:n] ^ g[:n], bitorder="big")
w = np.flatnonzero(x)
print("sha", hashlib.sha256(g.tobytes()).hexdigest()[:10], "sent", len(s) * 8, "got", len(g) * 8, "errors", len(w))
if len(w):
    print("first", w[0], "last", w[-1], "of", n * 8)
    if len(sys.argv) > 3:
        B = int(sys.argv[3])
        b, c = np.unique(w // B, return_counts=True)
        print(list(zip(b.tolist(), c.tolist()))[:40])
