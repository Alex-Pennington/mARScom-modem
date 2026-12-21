#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Durable, resumable batch of full-length conformance rows (plan section 4, Step 4).

  batch.py plan   STATE --build BUILD [--rows GLOB[,GLOB]] [--seconds S] [--allow-dirty]
  batch.py run    STATE [--build BUILD] [--cpus N] [--mem-budget-mb MB] [--retries N]
                  [--submit-remote URL --submit-branch BRANCH [--submit-checkout DIR]]
  batch.py drain  STATE            start no new row; let the running rows finish
  batch.py stop   STATE [--wait]   end the running rows now; they are recorded as interrupted
  batch.py status STATE            one text report from status.json
  batch.py verify STATE            recompute every record's sha256 and check it against its table row
  batch.py summary STATE           write STATE/SUMMARY.md
  batch.py submit STATE --remote URL --branch BRANCH [--checkout DIR]    one submit now

A row is the unit of work: it runs as one run_line.py process (its own process group) at full
length, data and channel seed 1. A record counts as done only when it is written to
STATE/records/ by temp file and rename, with its sha256 in STATE/ledger.jsonl. Rerun `run` on the
same STATE to resume: done rows whose records verify are skipped, an interrupted row starts again
from its beginning. One state directory never mixes commits. Exit code of `run`: 0 every runnable
row done, 1 rows left (drained, stopped or errors), 2 refused.
"""
import argparse
import fcntl
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import batch_lib as B
import runner_lib as R

GRACE_S = 8.0
CONTROL = ("drain", "stop", "submit-exit")


def killpg(pgid, sig):
    try:
        os.killpg(pgid, sig)
    except (ProcessLookupError, PermissionError):
        pass


def pid_alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def cmdline_has(pid, word):
    try:
        return word in Path(f"/proc/{pid}/cmdline").read_text()
    except OSError:
        return False


class Batch:
    def __init__(self, S, st, build, cpus, mem_budget_mb, retries=2, tick=1.0, grace=GRACE_S):
        self.S, self.st, self.build = S, st, build
        self.cpus, self.mem_budget_mb, self.retries = cpus, mem_budget_mb, retries
        self.tick, self.grace = tick, grace
        self.running = {}          # row_id -> info
        self.phase = "starting"
        self.stopping = False
        self.byid = {r["row_id"]: r for r in st["rows"]}
        self.fails = {}
        self.queue = []
        self.mem_boost = {}
        self.inv = {"t0": time.time(), "units_done": 0.0}
        self.bd = B.binaries_digest(st["binaries"])
        self.lock_fd = None
        self.submitter = None

    # ---- lock and control
    def acquire(self):
        self.S.dir.mkdir(parents=True, exist_ok=True)
        self.lock_fd = os.open(self.S.lock, os.O_RDWR | os.O_CREAT, 0o644)
        try:
            fcntl.flock(self.lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise SystemExit(f"{self.S.dir}: another `batch.py run` holds the lock")
        os.ftruncate(self.lock_fd, 0)
        os.write(self.lock_fd, f"{os.getpid()}\n".encode())

    def control(self, name):
        return (self.S.control / name).exists()

    def clear_control(self):
        self.S.control.mkdir(exist_ok=True)
        for n in CONTROL:
            (self.S.control / n).unlink(missing_ok=True)

    # ---- recovery after a kill of the batch itself
    def recover(self):
        """Attempts with a `start` and no `end` were cut off (the batch or the host died): kill any
        process group still alive, record them as interrupted, move unreferenced records aside."""
        events = self.S.ledger()
        ended = {(e["row_id"], e["attempt"]) for e in events if e.get("ev") == "end"}
        for e in events:
            if e.get("ev") == "start" and (e["row_id"], e["attempt"]) not in ended:
                pgid = e.get("pgid")
                if pgid and pid_alive(e["pid"]) and cmdline_has(e["pid"], "run_line.py"):
                    killpg(pgid, signal.SIGKILL)
                    time.sleep(0.2)
                adir = self.S.attempts / f"{e['row_id']}.a{e['attempt']}"
                self.cleanup_work(adir)
                self.S.append({"ev": "end", "row_id": e["row_id"], "attempt": e["attempt"], "outcome": "interrupted",
                               "exit_code": None, "start": e.get("start"), "end": B.utc(), "note": "cut off: the batch "
                               "or its host died; found at the next run", "log": f"attempts/{adir.name}/run.log"})
        keep = {Path(e["record"]).name for e in self.S.ledger() if e.get("ev") == "end" and e.get("outcome") == "done"}
        if self.S.records.exists():
            for f in self.S.records.iterdir():
                if f.name not in keep:
                    dst = self.S.attempts / "orphaned-records"
                    dst.mkdir(parents=True, exist_ok=True)
                    os.replace(f, dst / f"{int(time.time())}.{f.name.lstrip('.')}")

    @staticmethod
    def cleanup_work(adir):
        import shutil
        shutil.rmtree(adir / "work", ignore_errors=True)

    # ---- rows
    def todo(self):
        rs = B.row_states(self.S, self.st)
        for rid, i in rs.items():
            if i["problems"]:
                print(f"{rid}: {'; '.join(i['problems'])}: will run again", file=sys.stderr)
        return [r for r in self.st["rows"] if rs[r["row_id"]]["state"] != "done"]

    def guard_mb(self, row):
        m = self.mem_boost.get(row["row_id"]) or max(row["pred_mem_mb"] * 1.6, row["pred_mem_mb"] + 500)
        return int(min(m, max(self.mem_budget_mb, row["pred_mem_mb"] * 1.2)))

    def launch(self, row):
        S, st = self.S, self.st
        rid = row["row_id"]
        attempt = S.last_attempt().get(rid, 0) + 1
        adir = S.attempts / f"{rid}.a{attempt}"
        adir.mkdir(parents=True, exist_ok=True)
        (S.dir / "tmp").mkdir(exist_ok=True)
        cmd = [sys.executable, "-I", os.environ.get("CONF_BATCH_RUN_LINE") or str(HERE / "run_line.py"), B.unit_split(rid)[0], "--build", self.build,
               "--out", str(adir / "out"), "--work", str(adir / "work"), "--scratch", str(S.dir / "scratch"),
               "--data-seed", str(st["seeds"]["data"]), "--chan-seed", str(st["seeds"]["channel"]),
               "--max-rss-mb", str(self.guard_mb(row)), "--progress", str(adir / "progress.json")]
        if st.get("seconds_override") is not None:
            cmd += ["--seconds", str(st["seconds_override"])]
        if B.unit_split(rid)[1] != "file":
            cmd += ["--rx-path", B.unit_split(rid)[1]]
        env = dict(os.environ, TMPDIR=str(S.dir / "tmp"), CONF_SCRATCH=str(S.dir / "scratch"))
        log = open(adir / "run.log", "ab")
        p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, start_new_session=True, env=env)
        log.close()
        S.append({"ev": "start", "row_id": rid, "attempt": attempt, "pid": p.pid, "pgid": p.pid, "start": B.utc()})
        self.running[rid] = {"row_id": rid, "attempt": attempt, "proc": p, "adir": adir, "start_unix": time.time(),
                             "start": B.utc(), "mem_mb": row["pred_mem_mb"], "cpu": row["cpu"],
                             "end_est": time.time() + row["pred_wall_s"], "row": row, "progress": None}

    def finalize(self, info):
        S, st = self.S, self.st
        rid, adir, p, row = info["row_id"], info["adir"], info["proc"], info["row"]
        rc = p.returncode
        killpg(p.pid, signal.SIGKILL)         # any tool the row left behind
        self.cleanup_work(adir)
        end = B.utc()
        wall = round(time.time() - info["start_unix"], 1)
        ev = {"ev": "end", "row_id": rid, "attempt": info["attempt"], "exit_code": rc, "start": info["start"],
              "end": end, "wall_s": wall, "log": f"attempts/{adir.name}/run.log"}
        prog = B.read_json(adir / "progress.json") or {}
        ev["peak_rss_mb"] = prog.get("peak_rss_mb")
        recs = sorted((adir / "out").glob("*.json")) if (adir / "out").exists() else []
        if self.stopping and rc not in (0, 1):
            ev["outcome"] = "interrupted"
        elif rc in (0, 1) and len(recs) == 1:
            text = recs[0].read_bytes()
            try:
                rec = json.loads(text)
                probs = B.check_record(rec, row, st, text.decode())
            except ValueError as ex:
                rec, probs = None, [f"record is not JSON: {ex}"]
            if probs:
                ev.update(outcome="error", note="record failed the check: " + "; ".join(probs[:4]))
            else:
                name = B.record_name(rid, rec["record_class"], st)
                B.atomic_write(S.records / name, text)
                rt = rec["run_time"]
                ev.update(outcome="done", record=f"records/{name}", sha256=B.sha256_file(S.records / name),
                          result=rec["result"], eom=rec["receiver"].get("eom"), bit_errors=rec["bit_errors"], max_errors=rec["pass_line"]["max_errors"],
                          rx_s=rt["compute_s"].get("rx_s"), peak_rss_mb=rt["memory"]["peak_mb"],
                          wall_s=rt["wall_s"], modem_commit=st["modem_commit"], runner_commit=st["runner_commit"],
                          binaries_sha256=self.bd)
        elif rc == R.EXIT_GAP:
            ev.update(outcome="gap", note=(adir / "run.log").read_text()[-300:])
        else:
            ev["outcome"] = "error" if not self.stopping else "interrupted"
            tail = (adir / "run.log").read_text(errors="replace")[-400:] if (adir / "run.log").exists() else ""
            ev["note"] = tail.strip().splitlines()[-1] if tail.strip() else f"exit {rc}"
            if "--max-rss-mb" in tail:        # the memory guard tripped: give the next attempt more room
                self.mem_boost[rid] = min(self.mem_budget_mb, self.guard_mb(row) * 1.5)
        S.append(ev)
        del self.running[rid]
        if ev["outcome"] == "done":
            self.inv["units_done"] += row["pred_wall_s"]
        elif ev["outcome"] == "error":
            self.fails[rid] = self.fails.get(rid, 0) + 1
            if self.fails[rid] <= self.retries:
                self.queue.append(row)          # another try, after the rows still waiting
        print(f"{B.utc()} {rid} attempt {info['attempt']}: {ev['outcome']}" +
              (f" {ev['result']}" if ev.get("result") else "") + f" ({wall:.0f} s)", flush=True)

    def reap(self):
        for info in list(self.running.values()):
            if info["proc"].poll() is not None:
                self.finalize(info)

    def stop_all(self):
        """SIGTERM each row (run_line removes its work directory and exits 143), wait the grace
        period, then SIGKILL the whole process group of every row, tools included."""
        self.stopping = True
        for info in self.running.values():
            try:
                os.kill(info["proc"].pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        t_end = time.time() + self.grace
        while time.time() < t_end and any(i["proc"].poll() is None for i in self.running.values()):
            time.sleep(0.1)
        for info in self.running.values():
            killpg(info["proc"].pid, signal.SIGKILL)
            try:
                info["proc"].wait(timeout=10)
            except subprocess.TimeoutExpired:
                pass
        for info in list(self.running.values()):
            self.finalize(info)

    # ---- status
    def write_status(self, force=False):
        for info in self.running.values():
            info["progress"] = B.read_json(info["adir"] / "progress.json")
            if info["progress"] and info["progress"].get("peak_rss_mb"):
                info["mem_mb"] = max(info["row"]["pred_mem_mb"], info["progress"]["peak_rss_mb"])
        s = B.compute_status(self.S, self.st, list(self.running.values()), self.phase, self.inv, self.cpus,
                             self.mem_budget_mb)
        B.atomic_write(self.S.status_json, json.dumps(s, indent=1) + "\n")
        return s

    # ---- the submitter, a separate process that never blocks the rows
    def start_submitter(self, a):
        cmd = [sys.executable, "-I", str(HERE / "batch_submit.py"), "watch", str(self.S.dir), "--remote", a.submit_remote,
               "--branch", a.submit_branch]
        if a.submit_checkout:
            cmd += ["--checkout", a.submit_checkout]
        log = open(self.S.dir / "submit.log", "ab")
        self.submitter = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)

    def stop_submitter(self):
        if not self.submitter:
            return
        (self.S.control / "submit-exit").write_text("final submit and exit\n")
        try:
            self.submitter.wait(timeout=180)
        except subprocess.TimeoutExpired:
            killpg(self.submitter.pid, signal.SIGKILL)

    # ---- main loop
    def run(self, a):
        self.acquire()
        self.clear_control()
        self.recover()
        self.queue = queue = self.todo()
        self.S.append({"ev": "run", "pid": os.getpid(), "cpus": self.cpus, "mem_budget_mb": self.mem_budget_mb,
                       "queued": len(queue)})
        sig_stop = []
        for s in (signal.SIGINT, signal.SIGTERM):
            signal.signal(s, lambda *_: sig_stop.append(1))
        if a.submit_remote:
            self.start_submitter(a)
        t_status = 0.0
        self.phase = "running"
        try:
            while True:
                self.reap()
                if sig_stop or self.control("stop"):
                    self.phase = "stopping"
                    self.write_status()
                    self.stop_all()
                    self.phase = "stopped"
                    break
                if self.control("drain") and self.phase == "running":
                    self.phase = "draining"
                if self.phase == "running":
                    while True:
                        row = B.pick_next(self.queue, list(self.running.values()), time.time(), self.cpus,
                                          self.mem_budget_mb)
                        if not row:
                            break
                        self.queue.remove(row)
                        self.launch(row)
                if time.time() - t_status >= 2.0:
                    self.write_status()
                    t_status = time.time()
                if not self.running and (self.phase == "draining" or not self.queue):
                    self.phase = "drained" if (self.phase == "draining" and self.queue) else "finished"
                    break
                time.sleep(self.tick)
        finally:
            if self.running:
                self.stop_all()
            left = [r for r in self.st["rows"] if B.row_states(self.S, self.st, verify_files=False)[r["row_id"]]["state"] != "done"]
            if self.phase == "finished" and left:
                self.phase = "finished-with-errors"
            self.write_status()
            self.stop_submitter()
            for n in CONTROL:
                (self.S.control / n).unlink(missing_ok=True)
        return 0 if self.phase == "finished" else 1


def default_cpus():
    try:
        return len(os.sched_getaffinity(0))
    except AttributeError:
        return os.cpu_count() or 1


def request(S, name, wait=False):
    S.control.mkdir(parents=True, exist_ok=True)
    B.atomic_write(S.control / name, f"{B.utc()}\n")
    print(f"{name} requested in {S.dir}")
    if wait:
        fd = os.open(S.lock, os.O_RDWR | os.O_CREAT)
        fcntl.flock(fd, fcntl.LOCK_EX)         # blocks until the running batch exits
        os.close(fd)
        (S.control / name).unlink(missing_ok=True)
        print("batch has exited")


def text_status(S):
    s = B.read_json(S.status_json)
    if not s:
        return "no status.json yet"
    c = s["counts"]
    out = [f"{s['phase']}  updated {s['updated']}  modem {s['modem_commit'][:12]}",
           f"{s['pct']:.1f}% of signal time ({s['signal_s']['done']:.0f}/{s['signal_s']['total']:.0f} s), "
           f"ETA {s['eta']['utc'] or '-'} ({s['eta']['basis']})",
           f"rows: done {c['done']}/{c['runnable']} pass {c['passed']} fail {c['failed']} gap {c['gap']} "
           f"remaining {c['remaining']} running {c['running']} error {c['error']}"]
    out += [f"  {r['row_id']}  {r['pct']:.1f}%  {r['stage']}  ETA {r['eta_utc']}" for r in s["running"]]
    return "\n".join(out)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("plan", "run", "drain", "stop", "status", "verify", "summary", "submit"):
        q = sub.add_parser(name)
        q.add_argument("state")
        if name in ("plan", "run"):
            q.add_argument("--build", help="build dir made by build.sh (default $CONF_BUILD, then ./build)")
        if name == "plan":
            q.add_argument("--rows", help="GLOB[,GLOB]: only these rows (default every row)")
            q.add_argument("--seconds", type=float, help="short test run of every row, not conformance records")
            q.add_argument("--allow-dirty", action="store_true")
            q.add_argument("--rx-path", choices=("file", "stream", "both"), default="file",
                           help="receive path of every row: the file decoders (default), the station's live "
                                "receivers, or both (each row is then two units, `ROW` and `ROW@stream`)")
        if name == "run":
            q.add_argument("--cpus", type=int, default=default_cpus())
            q.add_argument("--mem-budget-mb", type=int, default=None, help="default: 85 percent of MemTotal")
            q.add_argument("--retries", type=int, default=2, help="retries of a row that had a run error")
            q.add_argument("--tick", type=float, default=1.0, help="seconds between scheduler passes")
            q.add_argument("--grace", type=float, default=GRACE_S, help="seconds a stopped row has before SIGKILL")
            q.add_argument("--submit-remote")
            q.add_argument("--submit-branch")
            q.add_argument("--submit-checkout")
        if name == "stop":
            q.add_argument("--wait", action="store_true")
        if name == "submit":
            q.add_argument("--remote", required=True)
            q.add_argument("--branch", required=True)
            q.add_argument("--checkout")
    a = p.parse_args(argv)
    S = B.State(a.state)
    build = lambda: str(Path(getattr(a, "build", None) or os.environ.get("CONF_BUILD") or R.REPO / "build").resolve())
    if a.cmd == "plan":
        st = B.make_plan(a.state, build(), a.rows.split(",") if a.rows else None, a.seconds, a.allow_dirty,
                        rx_paths=R.RX_PATHS if a.rx_path == "both" else (a.rx_path,))
        tot = sum(r["signal_s"] for r in st["rows"])
        print(f"planned {len(st['rows'])} rows ({tot / 3600:.1f} signal hours), {len(st['gaps'])} gaps; "
              f"modem {st['modem_commit'][:12]} runner {st['runner_commit'][:12]}")
        return 0
    if a.cmd == "run":
        st = S.load()
        b = build() if getattr(a, "build", None) or os.environ.get("CONF_BUILD") else st["build_dir"]
        bad = B.check_identity(S, st, b)
        if bad:
            print(f"refused: {', '.join(bad)} differ from the plan in {a.state} (one state directory never mixes "
                  "commits or binaries): plan a new state directory", file=sys.stderr)
            return 2
        if bool(a.submit_remote) != bool(a.submit_branch):
            print("refused: --submit-remote and --submit-branch go together", file=sys.stderr)
            return 2
        mem = a.mem_budget_mb or int(0.85 * st["host"]["mem_total_mb"] or 8000)
        return Batch(S, st, b, a.cpus, mem, a.retries, a.tick, a.grace).run(a)
    if a.cmd in ("drain", "stop"):
        request(S, a.cmd, getattr(a, "wait", False))
        return 0
    if a.cmd == "status":
        print(text_status(S))
        return 0
    st = S.load()
    if a.cmd == "verify":
        probs, n = B.verify(S, st)
        for x in probs:
            print("PROBLEM", x)
        print(f"verified {n} records of {len(st['rows'])} rows: {'OK' if not probs else str(len(probs)) + ' problems'}")
        return 1 if probs else 0
    if a.cmd == "summary":
        B.atomic_write(S.dir / "SUMMARY.md", B.summary_md(S, st))
        print(f"wrote {S.dir / 'SUMMARY.md'}")
        return 0
    if a.cmd == "submit":
        import batch_submit
        return batch_submit.main(["once", a.state, "--remote", a.remote, "--branch", a.branch] +
                                 (["--checkout", a.checkout] if a.checkout else []))


if __name__ == "__main__":
    sys.exit(main())
