"""Which D1/D2 read names the mode on m110_lan's live path (ctest appa_mode_read, issue #68 of
the parent repo).

m110_lan reads a preamble twice: the burst finder over up to three frames, which announces the
burst to the DTE, and the decoder at the frame it starts from. The audio here makes the two
disagree. It is a clean 150L transmission with whole preamble frames spliced from a 2400L one.
The two modes differ in D1 only (5,4 and 4,4; MIL-STD-188-110D Table XI), so every other symbol
of a frame is unchanged.

  decoder wrong  frame 0 is mostly 2400L, frames 1 on 150L: the finder reads 150L over three
                 frames, the decoder's frame reads 2400L
  finder wrong   frame 0 is mostly 150L, frames 1 and 2 2400L, frames 3 on 150L: the finder
                 reads 2400L, the decoder's frame reads 150L

Both must deliver the message as 150L. The whole packet sequence is checked: CARRIER DETECTED,
data, NO CARRIER (A.5.1.2.6, Figure A-10), preceded when the finder was wrong by its own
CARRIER DETECTED closed with NO CARRIER and no data.

Usage: python3 -I -B test/lan/appa_mode_read.py --server BUILD/bin/m110_lan --tx BUILD/bin/modem_tx_wav --work DIR
Exit 77 (skipped) when numpy is not installed.
"""
import argparse
import os
import struct
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import appa_dte as A  # noqa: E402  the DTE side: packets, CRC, handshake, server process

try:
    import numpy as np
except ImportError:
    print("SKIP: numpy is not installed")
    sys.exit(77)

FRAME = 9600  # samples of one 200 ms preamble frame at 48 kHz
R150, R2400 = (150, 720), (2400, 11520)  # data rate and blocking factor of 150L and 2400L


def tx(exe, work, mode, data):
    src, out = os.path.join(work, "data.bin"), os.path.join(work, f"tx_{mode}.wav")
    open(src, "wb").write(data)
    subprocess.run([exe, "--mode", mode, src, out], check=True, stdout=subprocess.DEVNULL)
    b = open(out, "rb").read()
    return b[:44], np.frombuffer(b[44:], dtype="<i2").astype(np.float64)


def spliced(right, wrong, frames):
    """`right` with preamble frame k replaced by (1 - w) right + w wrong for each k: w."""
    x = right.copy()
    onset = int(np.argmax(np.abs(right) > 0.01 * np.abs(right).max()))
    for k, w in frames.items():
        s = slice(onset + k * FRAME, onset + (k + 1) * FRAME)
        x[s] = (1 - w) * right[s] + w * wrong[s]
    return x


def run(a, tag, header, x):
    """The Carrier Detect and Data Transfer packets one transmission gives, in order."""
    srv = A.Server(a.server, a.work, tag, extra=("--rx-fast",))
    try:
        d = A.TcpDte(srv.tcp)
        A.handshake(d)
        srv.p.stdin.write(header + np.clip(np.round(x), -32768, 32767).astype("<i2").tobytes())
        srv.p.stdin.close()
        ev, end = [], time.time() + 90
        quiet = None
        while time.time() < end and (quiet is None or time.time() < quiet):
            p = d.get(0.2, lambda p: A.is_cmd(0x08)(p) or A.is_cmd(0x00)(p))
            if p is None:
                continue
            pl = A.payload(p)
            if pl[0] == 0x08:
                st, rate, bf = struct.unpack(">BII", pl[1:10])
                if st == 0 and not ev:
                    continue  # the state sent at connection
                ev.append(("carrier", rate, bf) if st == 1 else ("no carrier",))
                quiet = time.time() + 2 if st == 0 and any(e[0] == "data" for e in ev) else None
            else:
                ev.append(("data", bytes(pl[14:])))
        d.close()
        return ev
    finally:
        srv.stop()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--server", required=True)
    p.add_argument("--tx", required=True)
    p.add_argument("--work", required=True)
    a = p.parse_args()
    os.makedirs(a.work, exist_ok=True)
    data = A.payload_bytes(60, 68)
    header, right = tx(a.tx, a.work, "150L", data)
    _, wrong = tx(a.tx, a.work, "2400L", data)
    wrong = np.resize(wrong, right.shape)  # only its preamble frames are used
    failed = 0
    cases = [("decoder wrong", {0: 0.55}, []),
             ("finder wrong", {0: 0.4, 1: 1.0, 2: 1.0}, [("carrier",) + R2400, ("no carrier",)])]
    for name, frames, before in cases:
        ev = run(a, name.replace(" ", "_"), header, spliced(right, wrong, frames))
        got = b"".join(e[1] for e in ev if e[0] == "data")
        seq = []  # the packets, a run of data packets as one
        for e in ev:
            if e[0] != "data":
                seq.append(e)
            elif not seq or seq[-1] != ("data",):
                seq.append(("data",))
        want = before + [("carrier",) + R150, ("data",), ("no carrier",)]
        ok = seq == want and got == data
        failed += not ok
        print(f"{name}: {'PASS' if ok else 'FAIL'}: {seq}; {len(got)} bytes, "
              f"{'as sent' if got == data else 'not as sent'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
