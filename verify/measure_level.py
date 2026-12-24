#!/usr/bin/env python3
"""Scratch: m110_lan --tx-out level for every mode, base build against head build.

Level as gale-key takes it (mARScom-station tools/gale_key.py peak_dbfs): the largest |int16|
sample of the whole WAV, 20 log10(p / 32767), rounded to 3 places; refused over -6 + 0.02 dBFS.
"""
import argparse, hashlib, json, os, struct, subprocess, sys, threading, time, wave
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--base", required=True)
ap.add_argument("--head", required=True)
ap.add_argument("--src", required=True)
ap.add_argument("--work", required=True)
ap.add_argument("--shard", type=int, default=0)
ap.add_argument("--shards", type=int, default=1)
ap.add_argument("--out", required=True)
a = ap.parse_args()
sys.path.insert(0, os.path.join(a.src, "test", "lan"))
import appa_dte as A  # noqa: E402

M110A = "75S 75L 150S 150L 300S 300L 600S 600L 1200S 1200L 2400S 2400L 4800S".split()
M110D = [f"D{w}{i}" for w in range(14) for i in "USML" if not (w == 0 and i == "U")]
MODES = M110A + M110D
os.makedirs(a.work, exist_ok=True)
pid = [0]


def send(d, data):
    d.send(A.tcp_packet(0x00, b"\x01"))
    A.wait_tx_state(d, 3)
    chunks = [data[i:i + 4072] for i in range(0, len(data), 4072)]
    for i, c in enumerate(chunks):
        order = 2 if len(chunks) == 1 else 1 if i == 0 else 4 if i == len(chunks) - 1 else 3
        pid[0] += 1
        d.send(A.data_transfer(order, struct.pack(">4xQ", pid[0]), c))
    d.send(A.tcp_packet(0x00, b"\x02"))


def payloads(bf):
    long = min(14000, max(400, int(bf / 8 * 2.5)))
    for n, seeds in ((24, 12), (200, 12), (long, 6)):
        for s in range(seeds):
            yield n, s, A.payload_bytes(n, 1000 * n + s)
    yield 200, "zeros", bytes(200)
    yield 200, "ones", b"\xff" * 200


def read(path):
    with wave.open(path, "rb") as w:
        assert (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, 48000)
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)


def level(x):
    nz = np.nonzero(x)[0]
    body = x[nz[0]:nz[-1] + 1]
    p = float(np.abs(x).max())
    return int(p), round(20 * np.log10(p / 32767.0), 3), round(10 * np.log10(np.mean(body ** 2) / 32767.0 ** 2), 3)


def decode(exe, mode, wav, msg, tag):
    rxmode = "D3S" if mode.startswith("D") else mode
    s = A.Server(exe, a.work, tag, ["--mode", rxmode, "--rx-fast", "--rx-in", wav])
    d = A.TcpDte(s.tcp)
    try:
        A.handshake(d)
        _, data = A.collect_rx(d, 600)
        got = b"".join(A.payload(p)[14:] for p in data)
    finally:
        d.close()
        s.stop()
    return got[:len(msg)] == msg, len(got)


def transmit(mode):
    srv = {k: A.Server(exe, a.work, f"{k}_{mode}", ["--mode", mode, "--rx-fast"]) for k, exe in (("base", a.base), ("head", a.head))}
    dte = {k: A.TcpDte(s.tcp) for k, s in srv.items()}
    try:
        setup = {}
        for k, d in dte.items():
            for p in A.handshake(d):
                if p is not None and A.payload(p)[:1] == b"\x09":
                    setup[k] = struct.unpack(">II", A.payload(p)[1:9])
        n = 0
        for size, seed, msg in payloads(setup["head"][1]):
            n += 1
            out = {}
            for k in ("base", "head"):
                send(dte[k], msg)
                A.wait_tx_state(dte[k], 1, 300)
                wav = srv[k].wav_n(n)
                assert A.wait_file(wav, 120), (mode, size, seed, k)
                out[k] = wav
            yield size, seed, msg, out
    finally:
        for k in srv:
            dte[k].close()
            srv[k].stop()


rows = open(a.out, "w")
bad = []
for mi, mode in enumerate(MODES):
    if mi % a.shards != a.shard:
        continue
    t0 = time.time()
    worst = {}
    changed = []
    for size, seed, msg, out in transmit(mode):
        r = {"mode": mode, "size": size, "seed": seed}
        x = {}
        for k in ("base", "head"):
            x[k] = read(out[k])
            r[k] = level(x[k])
            r[k + "_sha"] = hashlib.sha256(open(out[k], "rb").read()).hexdigest()
        r["same"] = r["base_sha"] == r["head_sha"]
        if not r["same"]:
            assert x["base"].size == x["head"].size, "length changed"
            g = r["head"][0] / r["base"][0]
            r["gain_db"] = round(20 * float(np.log10(g)), 4)
            r["shape_err_lsb"] = float(np.abs(x["head"] - g * x["base"]).max())
            changed.append((size, seed, msg, out["head"], r))
        else:
            os.remove(out["base"])
            os.remove(out["head"])
        worst[(size, seed)] = r
    for size, seed, msg, wav, r in changed:
        r["decode_head"] = decode(a.head, mode, wav, msg, f"rx_{mode}")
        if not r["decode_head"][0]:
            r["decode_base"] = decode(a.base, mode, wav.replace("head_", "base_"), msg, f"rxb_{mode}")
            bad.append((mode, size, seed, r["decode_head"], r["decode_base"]))
    for r in worst.values():
        rows.write(json.dumps(r) + "\n")
    rows.flush()
    R = list(worst.values())
    for k in ("base", "head"):
        pk = [r[k][1] for r in R]
        rms = [r[k][2] for r in R]
        print(f"LEVEL {k} {mode:5s} n={len(R)} peak {min(pk):7.3f} .. {max(pk):7.3f} dBFS  rms {min(rms):7.3f} .. {max(rms):7.3f}  "
              f"over(-5.98)={sum(p > -5.98 for p in pk)} over(-6.0)={sum(p > -6.0 for p in pk)}", flush=True)
    sh = [r["shape_err_lsb"] for r in R if not r["same"]]
    print(f"SAME {mode:5s} identical={sum(r['same'] for r in R)} changed={len(sh)} max_shape_err_lsb={max(sh, default=0):.2f} "
          f"decoded={sum(bool(r.get('decode_head', (0,))[0]) for r in R)}/{len(sh)} t={time.time() - t0:.0f}s", flush=True)


# raw stdout (no file): printed for the record, short payload, paced at real time by the modem
def raw(exe, mode, msg):
    s = A.Server(exe, a.work, f"raw_{mode}", ["--mode", mode, "--tx-out", "-", "--tx-format", "raw"], capture_audio=True)
    buf = bytearray()
    t = threading.Thread(target=lambda: [buf.extend(c) for c in iter(lambda: s.p.stdout.read(4096), b"")], daemon=True)
    t.start()
    d = A.TcpDte(s.tcp)
    try:
        A.handshake(d)
        send(d, msg)
        A.wait_tx_state(d, 1, 300)
        time.sleep(1.0)
    finally:
        d.close()
        s.stop()
    t.join(5)
    return np.frombuffer(bytes(buf[:len(buf) & ~1]), dtype="<i2").astype(np.float64)


if a.shard == 0:
    for mode in ("75S", "600S", "2400S", "4800S", "D12S"):
        for k, exe in (("base", a.base), ("head", a.head)):
            p, pdb, rms = level(raw(exe, mode, A.payload_bytes(24, 7)))
            print(f"RAW {k} {mode:5s} peak {pdb:7.3f} dBFS rms {rms:7.3f}", flush=True)

print(f"DECODE_FAILURES {len(bad)}")
for b in bad:
    print("DECODE_FAIL", b)
