#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Writes the recordings the parser tests load: the real program's output, with its provenance header.

usage: python3 -I tests/recordings/make_recordings.py [--build DIR] [--out DIR]

DIR holds bM/bin/m110d_tx and bM/bin/m110d_rx (default: CONF_BUILD or build). Each file starts with
'# program', '# commit' (git HEAD of this repository, '-dirty' when the tree has changes), '# date' (UTC)
and '# command' lines and '# ---'. Run it on a host that has the build; commit nothing it did not write.
The recordings are never edited by hand.
"""
import argparse
import contextlib
import datetime
import io
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools")]


def header(program, command):
    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], check=True, capture_output=True,
                            text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--untracked-files=no"],
                           check=True, capture_output=True, text=True).stdout.strip()
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return (f"# program: {program}\n# commit: {commit}{'-dirty' if dirty else ''}\n# date: {now}\n"
            f"# command: {command}\n# ---\n").encode()


def m110d_rx_stream(build, out):
    """m110d_rx --stream -v over two real m110d_tx bursts: D8S cut short (no EOM) and D13S whole."""
    import gale_key
    import gale_tx
    import live_110d

    tx, rx = build / "bM/bin/m110d_tx", build / "bM/bin/m110d_rx"
    with tempfile.TemporaryDirectory(dir=out) as work:
        work = Path(work)
        audio, feed = live_110d.Audio(), bytearray(live_110d.HEADER)
        for mode, size, keep in (("D8S", 400, 0.5), ("D13S", 26, 1.0)):
            (work / "payload").write_bytes(bytes(range(size)) if size < 256 else bytes(i % 251 for i in range(size)))
            with patch.object(gale_tx, "APPD_TX", str(tx)), contextlib.redirect_stdout(io.StringIO()):
                rc = gale_tx.main(["--waveform", "110d", "--mode", mode, "--in", str(work / "payload"),
                                   "--out", str(work / "burst.wav")])
            if rc != 0:
                raise SystemExit(f"gale_tx {mode} exited {rc}")
            pcm = gale_key.to_out_rate(*gale_key.load_wav(str(work / "burst.wav"))).tobytes()
            pcm = pcm[:int(len(pcm) * keep) // 2 * 2]
            for piece in audio.push(pcm + bytes(2 * 96000)):
                feed.extend(piece)
    cmd = [str(rx), "--stream", "-v"]
    body = subprocess.run(cmd, input=bytes(feed), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True).stdout
    return header("m110d_rx", " ".join(("m110d_rx", "--stream", "-v")) + " < feed of m110d_tx D8S (cut at half) and D13S") + body


RECORDINGS = {"m110d_rx_stream.txt": m110d_rx_stream}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default=os.environ.get("CONF_BUILD") or str(ROOT / "build"))
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent))
    a = ap.parse_args()
    for name, make in RECORDINGS.items():
        data = make(Path(a.build), a.out)
        (Path(a.out) / name).write_bytes(data)
        print(f"wrote {name}: {len(data)} bytes")


if __name__ == "__main__":
    main()
