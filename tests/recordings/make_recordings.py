#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Writes the recordings the parser tests load: the real program's output, with its provenance header.

usage: python3 -I tests/recordings/make_recordings.py [--build DIR] [--out DIR]

DIR holds the programs (bM/bin/...) and the BUILD_STAMP that tests/modem_build.py wrote right after
the build (default DIR: CONF_BUILD, else the fixed build tests/modem_build.py makes). Each file starts with '# program', '# commit' (the commit of the
binary, from that stamp, refused unless it is this checkout's HEAD; '-dirty' when the build's tracked files had
changes), '# date' (UTC), '# binaries' (SHA-256 of each program used, checked against the stamp) and
'# command' lines and '# ---'. Build, stamp and record in one run, on the host that has the build; commit
nothing it did not write.
The recordings are never edited by hand.
"""
import argparse
import contextlib
import datetime
import hashlib
import io
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests")]
import modem_build  # noqa: E402


def stamp(build):
    """The build's BUILD_STAMP (tests/modem_build.py): commit, dirty flag and program hashes. The programs carry
    no version, so this is what names the commit they came from. Refused (BuildError) when it is missing or
    names another commit than this checkout's HEAD, so a recording never claims a commit its binary is not."""
    return modem_build.read_stamp(build)


def header(program, command, build, used):
    """Provenance header. 'commit' is the commit of the binary (from the build's stamp, checked against the
    hash of each program in `used`, paths relative to the build dir); '-dirty' when the build's tracked files
    had changes, which recording.py rejects."""
    st = stamp(build)
    bins = []
    for rel in used:
        got = hashlib.sha256((build / rel).read_bytes()).hexdigest()
        if st["sums"].get(rel) != got:
            raise SystemExit(f"{build / rel} is not the program the build stamp names (hash {got[:12]}, stamp "
                             f"{(st['sums'].get(rel) or 'none')[:12]}): rebuild, stamp and record in one run")
        bins.append(f"{Path(rel).name}={got}")
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return (f"# program: {program}\n# commit: {st['commit']}{'-dirty' if st['dirty'] else ''}\n# date: {now}\n"
            f"# binaries: {' '.join(bins)}\n# command: {command}\n# ---\n").encode()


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
    return header("m110d_rx", " ".join(("m110d_rx", "--stream", "-v")) + " < feed of m110d_tx D8S (cut at half) and D13S",
                  build, ("bM/bin/m110d_tx", "bM/bin/m110d_rx")) + body


# (mode, bytes, cut): the reports test_archive_check.ParserCheck reads. cut "full" keeps the whole signal (the
# EOM is in it, so the check prints its tail blocks). "noeom" ends the signal CUT_AFTER_S seconds (default 0.15)
# after the data's last bit. For most cases that is in the coder flush, before the EOM: the receiver ends the
# message without it and the check prints no tail blocks. For 300S 68 and 600L 800 the default cut loses the last
# byte(s) (67 and 720 bytes decode), so they are cut later, swept on the real modem: 300S 68 decodes all its bytes
# for cuts 0.18 to 0.56 s and 600L 800 for 1.16 to 3.70 s. There "noeom" means "all bytes decoded, the last
# partial block unjudged" (the report prints "tail not checked (the signal ends before the last block does)"),
# not "no EOM", and the cut also suppresses the tail-block lines. A 600S 3 byte message has its data and EOM in one
# block, so no cut decodes it without the EOM: it is recorded whole.
REENCODE_CASES = [("600S", 3, "full"), ("600S", 26, "full"), ("600S", 45, "noeom"), ("600S", 45, "full"),
                  ("600S", 89, "full"), ("600S", 100, "noeom"), ("600S", 135, "noeom"), ("300S", 68, "noeom"),
                  ("300S", 990, "full"), ("150S", 23, "noeom"), ("150S", 26, "noeom"), ("150S", 45, "noeom"),
                  ("150S", 102, "noeom"), ("600L", 720, "noeom"), ("600L", 800, "noeom"), ("600L", 1080, "noeom")]
CUT_AFTER_S = {("300S", 68): 0.37, ("600L", 800): 2.4}
LEAD_S = 0.5


def reencode_report(build, mode, n, cut):
    """reencode_check.py over the real modem_tx_wav's signal of n bytes 'x', decoded by the real m110a_rx."""
    import numpy as np
    from scipy.io import wavfile

    tx, rx = build / "bM/bin/modem_tx_wav", build / "bM/bin/m110a_rx"
    check = ROOT / "third_party/m110-modem/test/rx/reencode_check.py"
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as work:
        work = Path(work)
        (work / "p.bin").write_bytes(b"x" * n)
        subprocess.run([str(tx), "--mode", mode, "--lead", str(LEAD_S), "--tail", "0.5", str(work / "p.bin"),
                        str(work / "t.wav")], check=True, capture_output=True)
        rate, x = wavfile.read(work / "t.wav")
        if cut == "noeom":
            pre_s = 4.8 if mode.endswith("L") else 0.6
            end_s = LEAD_S + pre_s + n * 8 / int(mode[:-1]) + CUT_AFTER_S.get((mode, n), 0.15)
            x = x[:int(end_s * rate)]
        wavfile.write(work / "cut.wav", rate, x)
        cmd = [sys.executable, "-I", str(check), "cut.wav", "--rx", str(rx), "--tx", str(tx), "--work", str(work)]
        body = subprocess.run(cmd, cwd=work, check=True, capture_output=True, text=True).stdout
    if f"success=1 bytes={n} " not in body.splitlines()[0]:
        raise SystemExit(f"{mode} {n} {cut}: the receiver did not decode {n} bytes:\n{body}")
    return (header("reencode_check.py", f"reencode_check.py cut.wav --rx m110a_rx --tx modem_tx_wav; signal: "
                   f"modem_tx_wav --mode {mode} of {n} bytes 'x', cut {cut}",
                   build, ("bM/bin/modem_tx_wav", "bM/bin/m110a_rx")) + body.encode())


def reencode_reports(build, out):
    return {f"reencode_{m}_{n}_{c}.txt": reencode_report(build, m, n, c) for m, n, c in REENCODE_CASES}


RECORDINGS = {"m110d_rx_stream.txt": m110d_rx_stream}
MANY = [reencode_reports]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default=os.environ.get("CONF_BUILD") or str(modem_build.DEFAULT_BUILD))
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent))
    a = ap.parse_args()
    made = {name: make(Path(a.build), a.out) for name, make in RECORDINGS.items()}
    for many in MANY:
        made.update(many(Path(a.build), a.out))
    for name, data in made.items():
        (Path(a.out) / name).write_bytes(data)
        print(f"wrote {name}: {len(data)} bytes")


if __name__ == "__main__":
    main()
