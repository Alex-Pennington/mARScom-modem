#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Wall time and peak memory of reencode_serial.py on long bursts.

  python3 -I tests/bench_reencode_serial.py NAME [...]

Each case is one burst at high SNR with a 20 ppm clock error. The check runs as the station runs it:
its own process, one BLAS thread. Memory is the largest resident set of the check or its transmitter.
"""
import importlib.util
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import time

from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("t", HERE / "test_reencode_serial.py")
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)

# name -> (waveform, mode, message bytes)
CASES = {"WID0-long-1500B": ("110d", "WID0 long", 1500), "WID2-long-300s": ("110d", "WID2 long", 10800),
         "WID6-long-300s": ("110d", "WID6 long", 118000), "WID6-long-600s": ("110d", "WID6 long", 236000),
         "WID12-long-300s": ("110d", "WID12 long", 590000), "WID12-long-600s": ("110d", "WID12 long", 1180000),
         "3200L-300s": ("appc", "3200L", 118000), "9600L-300s": ("appc", "9600L", 355000)}


def main(name):
    waveform, mode, size = CASES[name]
    payload = t.message(5000, size)
    audio = t.channel(t.transmit(waveform, mode, payload), 5001, snr=40, ppm=20)
    with tempfile.TemporaryDirectory() as d:
        wav, data = os.path.join(d, "a.wav"), os.path.join(d, "p.bin")
        wavfile.write(wav, 8000, audio)
        Path(data).write_bytes(payload)
        before = time.monotonic()
        p = subprocess.run([sys.executable, "-I", str(t.SCRIPT), wav, "--waveform", waveform, "--mode", mode,
                            "--bytes", data, "--tx", t.TX[waveform], "--start", str(t.LEAD), "--work", d],
                           capture_output=True, text=True, env=dict(os.environ, OPENBLAS_NUM_THREADS="1"))
        wall = time.monotonic() - before
    peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024
    out = json.loads(p.stdout) if p.returncode == 0 else {"verdict": f"exit {p.returncode}: {p.stderr[-600:]}"}
    seconds = len(audio) / 8000 - t.LEAD - 1
    print(f"| {name} | {seconds:.0f} | {wall:.0f} | {wall / seconds:.2f} | {peak:.0f} | {out['verdict']} |"
          f" blocks {len(out.get('blocks', []))} {out.get('why', '')}", flush=True)


if __name__ == "__main__":
    for case in sys.argv[1:] or CASES:
        if len(sys.argv) == 2:
            main(case)
        else:  # one process a case, so each has its own memory peak
            subprocess.run([sys.executable, "-I", __file__, case], check=True)
