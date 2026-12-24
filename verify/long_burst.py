#!/usr/bin/env python3
"""Scratch: a transmission of several minutes, base and head m110_lan; level and byte-exact decode."""
import argparse, os, sys, time
import numpy as np
ap = argparse.ArgumentParser()
for k in ("base", "head", "src", "work", "mode"):
    ap.add_argument("--" + k, required=True)
ap.add_argument("--bytes", type=int, required=True)
a = ap.parse_args()
sys.argv = ["x", "--base", a.base, "--head", a.head, "--src", a.src, "--work", a.work, "--out", os.devnull, "--shard", "-1"]
import measure_level as m  # noqa: E402
A = m.A
msg = A.payload_bytes(a.bytes, 99)
x, ok = {}, True
for k, exe in (("base", a.base), ("head", a.head)):
    s = A.Server(exe, a.work, f"long_{k}_{a.mode}", ["--mode", a.mode, "--rx-fast"])
    d = A.TcpDte(s.tcp)
    t0 = time.time()
    try:
        A.handshake(d)
        m.send(d, msg)
        A.wait_tx_state(d, 1, 900)
        wav = s.wav_n(1)
        assert A.wait_file(wav, 900)
    finally:
        d.close()
        s.stop()
    x[k] = m.read(wav)
    p, pk, rms = m.level(x[k])
    print(f"LONG {k} {a.mode} {a.bytes}B {x[k].size / 48000:.1f}s peak_int={p} peak {pk} dBFS rms {rms} tx {time.time() - t0:.0f}s", flush=True)
    t0 = time.time()
    r = A.Server(exe, a.work, f"longrx_{k}_{a.mode}", ["--mode", "D3S", "--rx-fast", "--rx-max", "600", "--rx-in", wav])
    d = A.TcpDte(r.tcp)
    try:
        A.handshake(d)
        _, data = A.collect_rx(d, 1500)
        got = b"".join(A.payload(pk_)[14:] for pk_ in data)
    finally:
        d.close()
        r.stop()
    exact = got == msg
    print(f"LONG {k} {a.mode} decoded {len(got)} of {len(msg)} bytes exact={exact} rx {time.time() - t0:.0f}s", flush=True)
    if k == "head":
        ok = exact and pk <= -6.0
g = np.abs(x["head"]).max() / np.abs(x["base"]).max()
print(f"LONG {a.mode} gain_db {20 * np.log10(g):.4f} shape_err_lsb {np.abs(x['head'] - g * x['base']).max():.2f} same_length={x['base'].size == x['head'].size}")
sys.exit(0 if ok else 1)
