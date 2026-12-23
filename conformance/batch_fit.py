#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure peak memory and run time of rows at short lengths, to fit the batch model (batch.py).

  batch_fit.py --build BUILD --out DIR --seconds 300,600 [--lanes 2] ROW-ID [ROW-ID ...]

Each (row, seconds) runs as its own run_line.py process, `--lanes` at a time, with its record, log
and CPU time kept in DIR. Writes DIR/fit-data.json: one entry per run with the family, signal
seconds, peak MB of the row (and per stage), tx/channel/rx/wall seconds and CPU seconds.
Run it under `taskset` on a shared host.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import runner_lib as R


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("rows", nargs="+")
    p.add_argument("--build", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--seconds", default="300,600")
    p.add_argument("--lanes", type=int, default=2)
    a = p.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = R.load_rows()
    jobs = [(r, float(s)) for s in a.seconds.split(",") for r in a.rows]
    data, running = [], []

    def finish(j):
        proc, row_id, secs, t0, d = j
        _, status, ru = os.wait4(proc.pid, 0)
        proc.returncode = os.waitstatus_to_exitcode(status)
        recs = sorted(d.glob("*.json"))
        ent = {"row_id": row_id, "family": R.row_family(rows[row_id]), "seconds": secs,
               "exit": proc.returncode, "cpu_s": round(ru.ru_utime + ru.ru_stime, 1),
               "wall_s": round(time.monotonic() - t0, 1)}
        if recs:
            rec = json.loads(recs[0].read_text())
            rt = rec["run_time"]
            ent.update(signal_s=rec["duration"]["signal_s"], peak_mb=rt["memory"]["peak_mb"],
                       by_stage_mb=rt["memory"]["by_stage_mb"], compute_s=rt["compute_s"],
                       result=rec["result"], bit_errors=rec["bit_errors"])
        data.append(ent)
        print(json.dumps(ent), flush=True)
        (out / "fit-data.json").write_text(json.dumps(data, indent=1) + "\n")

    for row_id, secs in jobs:
        while len(running) >= a.lanes:
            finish(running.pop(0))
        d = out / f"{row_id}.{int(secs)}"
        d.mkdir(exist_ok=True)
        cmd = [sys.executable, "-I", str(HERE / "run_line.py"), row_id, "--seconds", str(secs), "--build", a.build,
               "--out", str(d), "--work", str(d / "work"), "--scratch", str(out / "scratch")]
        proc = subprocess.Popen(cmd, stdout=open(d / "run.log", "w"), stderr=subprocess.STDOUT)
        running.append((proc, row_id, secs, time.monotonic(), d))
    while running:
        finish(running.pop(0))


if __name__ == "__main__":
    main()
