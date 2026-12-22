#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""The end of a 110D file when the sample clock differs from the preamble's fit (modem#56).

  python3 -I test/110d/clock_tail.py <m110d_tx> <m110d_rx>

The file receiver fits the sample clock on the preamble and then tracks the timing. A small error
of the fit grows with the length of the message: 5 ppm over an hour is 18 ms, more than the
transmitter's filter tail. The last interleaver block (WID 0) or data frame (WID 1-13) is then in
the input at the tracked timing but not at the preamble's fit.

A short file reproduces it with a larger error: the preamble keeps its clock and everything after
it is resampled to run fast. No noise, nothing random but the payload.

A WID 0 file cut inside its last block must still deliver only the blocks before it, without EOM.
"""

import argparse
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import wave

import numpy as np

FS = 48000
SUPERFRAMES = 3
# TLC (4 blocks of 32) and the super-frames (18 Walsh symbols of 32 each), in samples (D.5.2.1)
PREAMBLE = (4 + 18 * SUPERFRAMES) * 32 * FS // 2400
# WID, payload bytes (two Long blocks with the EOM), clock error after the preamble
CASES = ((0, 120, 300e-6), (2, 700, 900e-6))


def read(path):
    with wave.open(str(path)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64)


def write(path, x):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FS)
        w.writeframes(np.rint(x).astype(np.int16).tobytes())


def fast_after_preamble(x, error):
    tail = np.arange(PREAMBLE, len(x) - 1, 1 + error)
    return np.concatenate([x[:PREAMBLE], np.interp(tail, np.arange(len(x)), x)])


def receive(rx, path):
    r = subprocess.run([str(rx), str(path)], capture_output=True, check=True)
    lines = dict(l.split(b"=", 1) for l in r.stdout.split(b"\n") if b"=" in l)
    return int(lines.get(b"eom", b"0")), int(lines.get(b"bytes", b"0")), int(lines.get(b"blocks", b"0"))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tx", type=Path)
    p.add_argument("rx", type=Path)
    a = p.parse_args()
    tx, rx = a.tx, a.rx
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        payload, clean, test = Path(tmp) / "payload", Path(tmp) / "clean.wav", Path(tmp) / "test.wav"
        for wid, nbytes, error in CASES:
            r = random.Random(wid)
            payload.write_bytes(bytes(r.randrange(256) for _ in range(nbytes)))
            subprocess.run([str(tx), "--wid", str(wid), "--interleaver", "l", "--superframes", str(SUPERFRAMES),
                            "--rate", str(FS), "--in", str(payload), "-o", str(clean)],
                           check=True, capture_output=True)
            x = read(clean)
            for name, err in (("nominal clock", 0.0), ("fast clock", error)):
                write(test, fast_after_preamble(x, err) if err else x)
                eom, got, blocks = receive(rx, test)
                ok = eom == 1 and got == nbytes
                failed += not ok
                print(f"WID {wid} {name}: eom={eom} bytes={got}/{nbytes} blocks={blocks} "
                      f"{'ok' if ok else 'FAIL'}")
            if wid == 0:
                # cut in the middle of the second block: a true end of the input
                write(test, x[:PREAMBLE + (len(x) - PREAMBLE) * 3 // 4])
                eom, got, blocks = receive(rx, test)
                ok = eom == 0 and got == 576 // 8 and blocks == 1
                failed += not ok
                print(f"WID {wid} cut in the last block: eom={eom} bytes={got} blocks={blocks} "
                      f"{'ok' if ok else 'FAIL'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
