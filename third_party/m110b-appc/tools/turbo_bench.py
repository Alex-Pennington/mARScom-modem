#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Bad-block bench for the turbo equaliser (docs/TURBO.md).

  turbo_bench.py gen   ROW SECONDS SEED... --dir D     make D/ROW.sSEED.wav (the channel output, 9600 Hz) and .bin (the data)
  turbo_bench.py eval  ROW SEED... --dir D [-- RX-ARGS]  run appc_rx on each, count blocks with any payload error

A block is "bad" when its decoded payload (info_bits_per_block bits of the data) has a bit error.
With APPC_TURBO_DEBUG set the first "round 0" disagreement count of each block is printed too.
Run from the repo root with CONF_SCRATCH and TMPDIR under the worktree; the build is build/dsp/appc_rx.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "conformance"))
import runner_lib as R  # noqa: E402
from scipy.io import wavfile  # noqa: E402



def gen(row_id, seconds, seed, d):
    rows = R.load_rows()
    row = rows[row_id]
    plan = R.plan_row(row)
    tools = R.Tools(REPO / "build")
    rate = plan["rate_bps"]
    nbits = (int(rate * seconds) // 8) * 8
    data, _ = R.make_data(row, nbits, 1)
    work = Path(d) / f"w.{os.getpid()}"
    work.mkdir(parents=True, exist_ok=True)
    x, _ = R.transmit(plan, tools, data, work, 9600, {})
    args, _ = R.channel_spec(row, row["snr_db"])
    wavfile.write(work / "in.wav", 9600, x)
    R.run_m110d_chan(tools, args, seed, work / "in.wav", work / "out.wav")
    fs, y = R.read_wav(work / "out.wav")
    wavfile.write(Path(d) / f"{row_id}.s{seed}.wav", fs, y)
    (Path(d) / f"{row_id}.bin").write_bytes(data)
    for f in work.iterdir():
        f.unlink()
    work.rmdir()


def evaluate(row_id, seed, d, rxargs):
    d = Path(d)
    out = d / f"o.{os.getpid()}"
    out.mkdir(exist_ok=True)
    env = dict(os.environ, APPC_TURBO_DEBUG="1")
    r = subprocess.run([os.environ.get("APPC_RX", str(REPO / "build/dsp/appc_rx")), *rxargs, "--out-dir", str(out), str(d / f"{row_id}.s{seed}.wav")],
                       capture_output=True, text=True, env=env)
    data = (d / f"{row_id}.bin").read_bytes()
    files = sorted(out.glob("*_b*.bin"))
    got = max((f.read_bytes() for f in files), key=len) if files else b""
    for f in files:
        f.unlink()
    out.rmdir()
    m = re.search(r"disagree with the decoded word", r.stderr)
    ncoded = int(re.search(r" of (\d+) coded bits", r.stderr).group(1)) if m else 110592
    bb = ncoded * 3 // 4 // 8
    nblk = (len(data) + bb - 1) // bb
    bad = []
    for b in range(nblk):
        a, c = data[b * bb:(b + 1) * bb], got[b * bb:(b + 1) * bb]
        e = sum(bin(x ^ y).count("1") for x, y in zip(a, c)) + 8 * abs(len(a) - len(c))
        bad.append(e)
    # first "round 0" line of each block: the log prints one per decoded block, in order
    r0 = [int(m.group(1)) for m in re.finditer(r"round 0: .* (\d+) of \d+ coded bits disagree", r.stderr)]
    # the final disagreement of each block: the last round line before the next "round 0"
    fin, cur = [], None
    for m in re.finditer(r"round (\d+): .* (\d+) of \d+ coded bits disagree", r.stderr):
        if m.group(1) == "0" and cur is not None:
            fin.append(cur)
        cur = int(m.group(2))
    if cur is not None:
        fin.append(cur)
    return bad, r0, fin


def main():
    a = sys.argv[1:]
    mode = a.pop(0)
    rx = []
    if "--" in a:
        i = a.index("--")
        a, rx = a[:i], a[i + 1:]
    d = a[a.index("--dir") + 1]
    a = [x for i, x in enumerate(a) if x != "--dir" and (i == 0 or a[i - 1] != "--dir")]
    row = a.pop(0)
    if mode == "gen":
        sec = float(a.pop(0))
        for s in a:
            gen(row, sec, int(s), d)
    else:
        nbad = ntot = 0
        for s in a:
            bad, r0, fin = evaluate(row, int(s), d, rx)
            nbad += sum(1 for e in bad if e)
            ntot += len(bad)
            print(f"seed {s}: errors/block {bad} round0 {r0} final {fin}", flush=True)
        print(f"bad blocks {nbad} of {ntot}")


main()
