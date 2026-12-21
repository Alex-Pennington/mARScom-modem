"""Stand-in for conformance/run_line.py in the batch tests (CONF_BATCH_RUN_LINE): it writes a record
that passes batch_lib.check_record, sleeps FAKE_SLEEP seconds first, leaves a child process, keeps
its pids in FAKE_PIDS and ends cleanly on SIGTERM like the real one."""
import argparse
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "conformance"))
import batch_lib as B
import runner_lib as R
from progress_lib import Progress

p = argparse.ArgumentParser()
p.add_argument("row_id")
for o in ("--build", "--out", "--work", "--scratch", "--data-seed", "--chan-seed", "--max-rss-mb", "--progress", "--seconds", "--rx-path"):
    p.add_argument(o)
a = p.parse_args()
signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
child = subprocess.Popen(["sleep", "300"])
if os.environ.get("FAKE_PIDS"):
    with open(os.environ["FAKE_PIDS"], "a") as f:
        f.write(f"{os.getpid()} {child.pid}\n")
Path(a.work).mkdir(parents=True, exist_ok=True)
prog = Progress(a.progress, interval=0.2, stage_fn=lambda: "rx", peak_fn=lambda: 123.0).start() if a.progress else None
fail = os.environ.get("FAKE_FAIL", "")
time.sleep(float(os.environ.get("FAKE_SLEEP", "0.3")))
child.kill()
if fail and a.row_id.startswith(fail):
    print("run error: boom", file=sys.stderr)
    sys.exit(2)
row = R.load_rows()[a.row_id]
plan = R.plan_row(row)
secs = float(a.seconds) if a.seconds else None
bits = B.expected_bits(row, plan, secs)
commit, dirty = R.repo_state()
rec = {"schema": R.SCHEMA, "record_class": "short-run" if secs else "conformance", "conformance": not secs,
       "edition": row["edition"], "row_id": a.row_id, "table": row["table"], "rate_bps": plan["rate_bps"],
       "interleaver": row["interleaver"], "simulator": {"name": "m110d_chan"},
       "modem": {"commit": commit, "tree_dirty": False},
       "seeds": {"data": int(a.data_seed), "channel": int(a.chan_seed)}, "data": {"bits": bits},
       "duration": {"override": f"--seconds {secs}" if secs else None, "full_length": not secs},
       "bits_sent": bits, "bit_errors": 0, "alignment": {"missing_bits": 0, "extra_bits": 0},
       "receiver": {"acquired": True, "eom": True},
       "pass_line": {"max_ber": row["max_ber"], "max_errors": R.pass_line_errors(row["max_ber"], bits)},
       "result": "pass", "run_status": "complete",
       "run_time": {"start": B.utc(), "end": B.utc(), "compute_s": {"rx_s": 1.5}, "wall_s": 2.0,
                    "memory": {"peak_mb": 123.0}}}
stream = a.rx_path == "stream"
if stream:
    rec["rx_path"] = "stream"
    if os.environ.get("FAKE_STREAM_FAIL"):          # the stream path fails the row where the file path passed
        rec.update(bit_errors=bits, result="fail", receiver={"acquired": True, "eom": False})
if row["kind"] == "sync":
    rec["pass_line"] = {"max_ber": None, "max_errors": None}
out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)
(out / f"{a.row_id}__{rec['record_class']}__d{a.data_seed}c{a.chan_seed}{R.STREAM_SUFFIX if stream else ''}.json").write_text(json.dumps(rec) + "\n")
if prog:
    prog.stop()
