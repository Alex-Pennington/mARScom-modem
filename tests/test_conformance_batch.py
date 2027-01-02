"""Conformance batch: state and resume (including a kill in the middle of a row), drain and stop,
packing, the progress file, verify, the submitter against a local bare repo, and the status
renderer. The rows run through the real conformance/run_line.py and the real modem programs of a
build (CONF_BUILD or ./build: JOBS=4 sh build.sh build). Every record in a test is one a real run
made; no test writes a verdict the modem did not produce. The classes that run rows skip without a
build (python3 -I tests/test_conformance_batch.py)."""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "conformance"))
import batch
import batch_lib as B
import batch_status
import batch_submit
import runner_lib as R
from progress_lib import Progress

BUILD = Path(os.environ.get("CONF_BUILD") or ROOT / "build")
HAVE_BUILD = all(R.Tools(BUILD).path(n).exists() for n in B.BINARIES if n != "m110d_chan")
HAVE_LAN = HAVE_BUILD and R.Tools(BUILD).path("m110_lan").exists()
NO_BUILD = "needs a build: JOBS=4 sh build.sh build (or CONF_BUILD)"
ROWS = "110A-*L-2f-5ms-5hz"          # 75, 150 and 300 bps rows
SECONDS = 30                         # signal seconds of each real row
RUN_TIMEOUT = 1800                   # a batch of real rows, seconds
SCRATCH = ROOT / ".scratch" / "test-batch"
LIVE = []                            # the batch processes a test started, killed at cleanup


def batch_env(env=None):
    e = {k: v for k, v in os.environ.items() if k != "CONF_BATCH_RUN_LINE"}      # always the real run_line.py
    e.update(env or {})
    return e


def cli(*args, env=None, **kw):
    return subprocess.run([sys.executable, "-I", str(ROOT / "conformance" / "batch.py"), *map(str, args)],
                          capture_output=True, text=True, env=batch_env(env), **kw)


def popen_run(state, build, *extra, env=None):
    p = subprocess.Popen([sys.executable, "-I", str(ROOT / "conformance" / "batch.py"), "run", str(state), "--build",
                          str(build), "--tick", "0.2", "--grace", "2", *map(str, extra)],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True,
                         env=batch_env(env))
    LIVE.append(p)
    return p


def group_members(pgid):
    """Live (not zombie) processes of one process group: the row's run_line.py and the tools it started."""
    out = []
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            with open(f"/proc/{d}/stat") as f:
                rest = f.read().rsplit(")", 1)[1].split()
        except (OSError, IndexError):
            continue
        if rest[0] != "Z" and int(rest[2]) == pgid:
            out.append(int(d))
    return out


def started(S):
    """The process groups of the rows the batch has started, from its ledger."""
    return [e["pgid"] for e in S.ledger() if e["ev"] == "start"]


def wait_for(cond, timeout=120):
    t = time.time() + timeout
    while time.time() < t:
        if cond():
            return True
        time.sleep(0.1)
    return False


def results(S):
    """{record file name: the real record} of a state's records directory."""
    return {p.name: json.loads(p.read_text()) for p in sorted(S.records.glob("*.json"))}


class Scratch(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(parents=True, exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(dir=SCRATCH))
        self.addCleanup(self.cleanup)

    def cleanup(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


@unittest.skipUnless(HAVE_BUILD, NO_BUILD)
class Base(Scratch):
    @classmethod
    def setUpClass(cls):
        R.Tools(BUILD).require("m110d_chan")        # the simulator is built once, from the repo's source

    def setUp(self):
        super().setUp()
        self.build = BUILD
        self.state = self.tmp / "state"

    def cleanup(self):
        for p in LIVE:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except OSError:
                pass
            p.wait()
            if p.stdout:
                p.stdout.close()
        LIVE.clear()
        for pgid in started(B.State(self.state)):
            try:
                os.killpg(pgid, signal.SIGKILL)
            except OSError:
                pass
        super().cleanup()

    def plan(self, **kw):
        kw.setdefault("rows_glob", [ROWS])
        kw.setdefault("seconds", SECONDS)
        return B.make_plan(self.state, self.build, allow_dirty=True, **kw)


class Packing(unittest.TestCase):
    def row(self, mem, wall, cpu=1.0):
        return {"pred_mem_mb": mem, "pred_wall_s": wall, "cpu": cpu}

    def run_(self, mem, end, cpu=1.0):
        return {"mem_mb": mem, "end_est": end, "cpu": cpu}

    def test_cpu_limit(self):
        q = [self.row(10, 100)]
        self.assertIsNone(B.pick_next(q, [self.run_(10, 50), self.run_(10, 60)], 0, 2, 1000))
        self.assertIs(B.pick_next(q, [self.run_(10, 50)], 0, 2, 1000), q[0])

    def test_memory_limit_and_oversize_alone(self):
        big = self.row(900, 100)
        self.assertIsNone(B.pick_next([big], [self.run_(200, 50)], 0, 4, 1000))
        self.assertIs(B.pick_next([big], [], 0, 4, 500), big)          # larger than the budget: alone

    def test_backfill_only_what_ends_before_the_head_can_start(self):
        head, quick, slow = self.row(800, 500), self.row(100, 30), self.row(100, 400)
        running = [self.run_(500, 100)]
        self.assertIs(B.pick_next([head, slow, quick], running, 0, 4, 1000), quick)   # ends at 30 <= 100
        self.assertIsNone(B.pick_next([head, slow], running, 0, 4, 1000))             # 400 > 100: head would wait

    def test_longest_first_order(self):
        rows = R.load_rows()
        p = [B.predict(R.row_family(rows[r]), 18000 if "poor" in r else 300) for r in ("110B-C-9600VL-poor", "110B-C-9600VL-awgn")]
        self.assertGreater(p[0]["pred_wall_s"], p[1]["pred_wall_s"])
        self.assertGreater(p[0]["pred_mem_mb"], p[1]["pred_mem_mb"])


class Plan(Base):
    def test_full_plan_counts_and_order(self):
        st = B.make_plan(self.state, self.build, allow_dirty=True)
        self.assertEqual((len(st["rows"]), len(st["gaps"])), (91, 25))
        fam = {}
        for r in st["rows"]:
            fam[r["family"]] = fam.get(r["family"], 0) + 1
        self.assertEqual(fam, {"serial": 33, "appc": 26, "appd": 32})
        self.assertAlmostEqual(sum(r["signal_s"] for r in st["rows"]) / 3600, 171.0, delta=1.0)
        w = [r["pred_wall_s"] for r in st["rows"]]
        self.assertEqual(w, sorted(w, reverse=True))
        self.assertTrue(all(g["reason"] for g in st["gaps"]))

    def test_same_plan_twice_is_fine_and_other_commit_is_refused(self):
        self.plan()
        self.plan()
        d = json.loads((self.state / "state.json").read_text())
        d["modem_commit"] = "0" * 40
        (self.state / "state.json").write_text(json.dumps(d))
        with self.assertRaises(SystemExit):
            self.plan()
        r = cli("run", self.state, "--build", self.build)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("modem_commit", r.stderr)

    def test_binary_change_is_refused(self):
        shadow = self.tmp / "shadow"            # the real programs by link; the test changes only its own copy of one
        for n in B.BINARIES:
            dst = R.Tools(shadow).path(n)
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.symlink_to(R.Tools(self.build).path(n))
        B.make_plan(self.state, shadow, rows_glob=[ROWS], seconds=SECONDS, allow_dirty=True)
        changed = R.Tools(shadow).path("appc_rx")
        changed.unlink()
        changed.write_text("changed")
        r = cli("run", self.state, "--build", shadow)
        self.assertEqual(r.returncode, 2)
        self.assertIn("binaries", r.stderr)


class RunResume(Base):
    def run_all(self, *extra, env=None):
        p = popen_run(self.state, self.build, "--cpus", 2, *extra, env=env)
        out, _ = p.communicate(timeout=RUN_TIMEOUT)
        return p.returncode, out

    def test_run_resume_verify_tamper(self):
        self.plan()
        rc, out = self.run_all()
        self.assertEqual(rc, 0, out)
        S = B.State(self.state)
        st = S.load()
        self.assertEqual(len(list(S.records.glob("*.json"))), 3)
        self.assertEqual(B.verify(S, st), ([], 3))
        starts = lambda: sum(1 for e in S.ledger() if e["ev"] == "start")
        self.assertEqual(starts(), 3)
        rc, out = self.run_all()                       # resume: nothing to do
        self.assertEqual((rc, starts()), (0, 3), out)
        # tamper: a changed record no longer verifies and its row runs again
        rec = next(S.records.glob("*.json"))
        rec.write_text(rec.read_text() + " ")
        probs, _ = B.verify(S, st)
        self.assertTrue(any("sha256" in x for x in probs), probs)
        self.assertEqual(cli("verify", self.state).returncode, 1)
        rc, out = self.run_all()
        self.assertEqual((rc, starts()), (0, 4), out)
        self.assertEqual(B.verify(S, st)[0], [])
        self.assertEqual(len(list((S.attempts).glob("*.a*"))), 4)    # every attempt kept

    def test_record_for_other_commit_fails_verify(self):
        self.plan()
        self.run_all()
        S = B.State(self.state)
        st = S.load()
        rec = next(S.records.glob("*.json"))
        d = json.loads(rec.read_text())
        d["modem"]["commit"] = "1" * 40
        rec.write_text(json.dumps(d))
        ev = [e for e in S.ledger() if e.get("outcome") == "done" and e["record"].endswith(rec.name)][0]
        S.append(dict(ev, sha256=B.sha256_file(rec)))        # even with a matching hash the commit is wrong
        probs, _ = B.verify(S, st)
        self.assertTrue(any("pinned" in x for x in probs), probs)

    def test_errors_retry_and_keep_attempts(self):
        rid = "110A-75L-2f-5ms-5hz"
        self.plan(rows_glob=[rid])
        S = B.State(self.state)
        for a in (1, 2):        # the first two attempts cannot make their record directory: the real run_line.py exits 2
            d = S.attempts / f"{rid}.a{a}"
            d.mkdir(parents=True)
            (d / "out").write_text("a file where the record directory goes\n")
        rc, out = self.run_all("--retries", 1)
        self.assertEqual(rc, 1, out)
        ends = [e for e in S.ledger() if e["ev"] == "end"]
        self.assertEqual([e["outcome"] for e in ends], ["error", "error"])
        self.assertEqual(len(list(S.attempts.glob("*.a*/run.log"))), 2)
        rc, out = self.run_all()                        # next invocation retries and succeeds
        self.assertEqual(rc, 0, out)
        self.assertEqual(len(list(S.attempts.glob("*.a*"))), 3)

    def test_kill_in_the_middle_of_a_row(self):
        self.plan()
        S = B.State(self.state)
        p = popen_run(self.state, self.build, "--cpus", 2)
        self.assertTrue(wait_for(lambda: len(started(S)) >= 2))
        os.kill(p.pid, signal.SIGKILL)                  # the batch dies, the rows' groups do not
        p.wait()
        groups = started(S)
        self.assertTrue(any(group_members(g) for g in groups))
        self.assertFalse(any(e["ev"] == "end" for e in S.ledger()))
        rc, out = self.run_all()
        self.assertEqual(rc, 0, out)
        self.assertTrue(wait_for(lambda: not any(group_members(g) for g in groups[:2])))
        ends = [e for e in S.ledger() if e["ev"] == "end"]
        self.assertEqual(sorted(e["outcome"] for e in ends).count("interrupted"), 2)
        self.assertEqual(sorted(e["outcome"] for e in ends).count("done"), 3)
        self.assertEqual(B.verify(S, S.load()), ([], 3))
        # the interrupted attempts' logs are still there
        self.assertGreaterEqual(len(list(S.attempts.glob("*.a1/run.log"))), 3)

    def test_second_run_is_refused_while_one_holds_the_lock(self):
        self.plan()
        p = popen_run(self.state, self.build, "--cpus", 1)
        self.assertTrue(wait_for(lambda: started(B.State(self.state))))
        r = cli("run", self.state, "--build", self.build)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("lock", r.stderr + r.stdout)
        cli("stop", self.state)
        p.communicate(timeout=60)

    def test_drain_lets_running_rows_finish_and_starts_nothing_new(self):
        self.plan()
        S = B.State(self.state)
        p = popen_run(self.state, self.build, "--cpus", 1)
        self.assertTrue(wait_for(lambda: any(e["ev"] == "start" for e in S.ledger())))
        self.assertEqual(cli("drain", self.state).returncode, 0)
        out, _ = p.communicate(timeout=RUN_TIMEOUT)
        self.assertEqual(p.returncode, 1, out)
        ev = S.ledger()
        self.assertEqual(sum(1 for e in ev if e["ev"] == "start"), 1)
        self.assertEqual([e["outcome"] for e in ev if e["ev"] == "end"], ["done"])
        self.assertEqual(json.loads((self.state / "status.json").read_text())["phase"], "drained")
        rc, out = self.run_all()                        # the drain request does not outlive the run
        self.assertEqual(rc, 0, out)

    def test_stop_ends_rows_kills_groups_and_resume_reruns_them(self):
        self.plan()
        S = B.State(self.state)
        p = popen_run(self.state, self.build, "--cpus", 2)
        self.assertTrue(wait_for(lambda: len(started(S)) >= 2))
        t = time.time()
        self.assertEqual(cli("stop", self.state, "--wait").returncode, 0)
        p.communicate(timeout=60)
        self.assertLess(time.time() - t, 30)
        groups = started(S)
        self.assertTrue(wait_for(lambda: not any(group_members(g) for g in groups)), "a row's process survived the stop")
        ends = [e for e in S.ledger() if e["ev"] == "end"]
        self.assertEqual([e["outcome"] for e in ends], ["interrupted"] * 2)
        self.assertEqual(list(S.records.glob("*.json")), [])
        self.assertEqual(len(list(S.attempts.glob("*.a1/run.log"))), 2)
        self.assertFalse(list(S.attempts.glob("*/work")))               # their scratch is gone
        rc, out = self.run_all()
        self.assertEqual(rc, 0, out)
        self.assertEqual(B.verify(S, S.load()), ([], 3))
        self.assertEqual(max(e["attempt"] for e in S.ledger() if e["ev"] == "end"), 2)

    def test_status_and_summary(self):
        self.plan()
        self.run_all()
        s = json.loads((self.state / "status.json").read_text())
        recs = results(B.State(self.state))
        passed = sum(1 for r in recs.values() if r["result"] == "pass")
        self.assertEqual((s["counts"]["done"], s["counts"]["passed"], s["counts"]["failed"], s["phase"]),
                         (3, passed, 3 - passed, "finished"))
        self.assertEqual(s["pct"], 100.0)
        self.assertEqual(cli("summary", self.state).returncode, 0)
        md = (self.state / "SUMMARY.md").read_text()
        self.assertEqual(md.count("](records/"), 3)
        for r in recs.values():             # the verdict each real record carries is the one the summary shows
            self.assertIn(r["result"].upper(), md)
        self.assertIn("short run", md.lower())
        full = B.make_plan(self.tmp / "full", self.build, allow_dirty=True)
        self.assertIn("GAP", B.summary_md(B.State(self.tmp / "full"), full))


@unittest.skipUnless(HAVE_LAN, "needs a build with m110_lan: JOBS=4 sh build.sh build")
class BothPaths(Base):
    """The stream path next to the file path: one unit per row and path, the file units and records
    exactly what they were, a stream record named with the suffix, and a summary with both side by side."""

    def run_all(self, *extra, env=None):
        p = popen_run(self.state, self.build, "--cpus", 2, *extra, env=env)
        out, _ = p.communicate(timeout=RUN_TIMEOUT)
        self.assertEqual(p.returncode, 0, out)

    def test_file_plan_is_unchanged(self):
        st = self.plan()
        self.assertNotIn("rx_paths", st)
        self.assertNotIn("m110_lan", st["binaries"])
        self.assertTrue(all("table_row" not in r and "@" not in r["row_id"] for r in st["rows"]))
        self.assertEqual(B.record_name("110A-75L-2f-5ms-5hz", "short-run", st),
                         "110A-75L-2f-5ms-5hz__short-run__d1c1.json")
        self.assertNotIn("rx_paths", B.make_plan(self.tmp / "s2", self.build, allow_dirty=True, rx_paths=("file",)))

    def test_both_paths_plan_two_units_per_row(self):
        st = self.plan(rx_paths=("file", "stream"))
        self.assertEqual(st["rx_paths"], ["file", "stream"])
        self.assertIn("m110_lan", st["binaries"])
        ids = [r["row_id"] for r in st["rows"]]
        self.assertEqual(len(ids), 6)
        self.assertEqual(len(set(ids)), 6)
        for r in st["rows"]:
            if r["row_id"].endswith("@stream"):
                self.assertEqual((r["table_row"], r["rx_path"]), (r["row_id"][:-7], "stream"))
        full = B.make_plan(self.tmp / "full", self.build, allow_dirty=True, rx_paths=("file", "stream"))
        self.assertEqual((len(full["rows"]), len(full["gaps"])), (182, 25))
        self.assertEqual(B.unit_split("110A-75L-2f-5ms-5hz@stream"), ("110A-75L-2f-5ms-5hz", "stream"))
        self.assertEqual(B.record_name("110A-75L-2f-5ms-5hz@stream", "short-run", st),
                         "110A-75L-2f-5ms-5hz__short-run__d1c1__stream.json")
        with self.assertRaises(SystemExit):          # a state never mixes plans: file-only against both
            B.make_plan(self.state, self.build, rows_glob=[ROWS], seconds=SECONDS, allow_dirty=True)

    def test_run_names_verify_and_summary(self):
        self.plan(rx_paths=("file", "stream"))
        self.run_all()
        names = sorted(p.name for p in (self.state / "records").iterdir())
        self.assertEqual(len(names), 6, names)
        self.assertEqual(sum(n.endswith("__stream.json") for n in names), 3)
        self.assertIn("110A-75L-2f-5ms-5hz__short-run__d1c1.json", names)     # the file record's name is unchanged
        self.assertEqual(cli("verify", self.state).returncode, 0)
        recs = {json.loads(p.read_text())["row_id"] + ("@stream" if p.name.endswith("__stream.json") else ""):
                json.loads(p.read_text()) for p in (self.state / "records").iterdir()}
        self.assertTrue(all("rx_path" not in r for k, r in recs.items() if "@" not in k))
        self.assertTrue(all(r["rx_path"] == "stream" for k, r in recs.items() if "@" in k))
        self.assertEqual(cli("summary", self.state).returncode, 0)
        md = (self.state / "SUMMARY.md").read_text()
        self.assertIn("File result", md)
        self.assertIn("Stream result", md)
        # the verdicts are the real receivers': a row differs exactly when its file and stream records do
        differ = [r for r in {k.split("__")[0] for k in names}
                  if len({recs[r]["result"], recs[r + "@stream"]["result"]}) > 1]
        self.assertEqual(md.count("**DIFFER**"), len(differ))
        self.assertEqual(md.count("](records/"), 6)
        self.assertIn(f"Lines where the paths differ: {len(differ)}", md)

    def test_a_record_of_the_wrong_path_fails_the_check(self):
        st = self.plan(rx_paths=("file", "stream"))
        self.run_all()
        by = {r["row_id"]: r for r in st["rows"]}
        f = self.state / "records" / "110A-75L-2f-5ms-5hz__short-run__d1c1__stream.json"
        rec = json.loads(f.read_text())
        self.assertEqual(B.check_record(rec, by["110A-75L-2f-5ms-5hz@stream"], st), [])
        self.assertTrue(any("rx_path" in p for p in B.check_record(rec, by["110A-75L-2f-5ms-5hz"], st)))
        del rec["rx_path"]
        self.assertTrue(any("rx_path" in p for p in B.check_record(rec, by["110A-75L-2f-5ms-5hz@stream"], st)))


class ProgressAndStatus(Scratch):
    def test_progress_file_is_atomic_json_with_bits(self):
        f = self.tmp / "p.json"
        pr = Progress(f, interval=0.05, stage_fn=lambda: "score", peak_fn=lambda: 5.0).start()
        pr.set_total(800)
        pr.scored(400)
        seen = []
        t = time.time()
        while time.time() - t < 0.5:
            seen.append(json.loads(f.read_text()))          # never a partial file
            time.sleep(0.01)
        pr.stop()
        self.assertEqual((seen[-1]["bits_scored"], seen[-1]["bits_total"], seen[-1]["stage"]), (400, 800, "score"))
        self.assertEqual(json.loads(f.read_text())["stage"], "done")
        self.assertFalse(list(self.tmp.glob("*.tmp")))

    def test_scorer_reports_bits(self):
        got = self.tmp / "got.bin"
        data = bytes(range(256)) * 40
        got.write_bytes(data)
        calls = []
        res = R.count_errors_stream(iter([data[:4096], data[4096:]]), got, calls.append)
        self.assertEqual(res["bit_errors"], 0)
        self.assertEqual(calls, [4096 * 8, len(data) * 8])

    def test_row_pct(self):
        sh = {"tx": 0.1, "channel": 0.1, "rx": 0.75, "score": 0.05}
        self.assertEqual(B.row_pct({"stage": "done"}, 100, sh, 5), 1.0)
        self.assertAlmostEqual(B.row_pct({"stage": "score", "bits_scored": 50, "bits_total": 100}, 100, sh, 5), 0.975)
        self.assertAlmostEqual(B.row_pct({"stage": "rx", "stage_s": 37.5}, 100, sh, 5), 0.2 + 0.75 * 0.5)
        self.assertEqual(B.row_pct({"stage": "tx", "stage_s": 0}, 100, sh, 0), 0.0)
        self.assertLess(B.row_pct({"stage": "rx", "stage_s": 9999}, 100, sh, 5), 1.0)


@unittest.skipUnless(HAVE_BUILD, NO_BUILD)
class StatusFigures(Base):
    def test_status_figures(self):
        st = self.plan()
        S = B.State(self.state)
        run = [{"row_id": st["rows"][0]["row_id"], "attempt": 1, "start_unix": time.time() - 10,
                "progress": {"stage": "rx", "stage_s": 1, "peak_rss_mb": 50}, "mem_mb": 100, "cpu": 1}]
        s = B.compute_status(S, st, run, "running", {"t0": time.time() - 5, "units_done": 0}, 4, 1000)
        self.assertEqual((s["counts"]["running"], s["counts"]["remaining"], s["counts"]["gap"]), (1, 2, len(st["gaps"])))
        self.assertGreater(s["running"][0]["pct"], 0)
        self.assertIsNotNone(s["eta"]["utc"])


class Renderer(unittest.TestCase):
    STRIP = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")

    def check(self, lines, width=80, height=25):
        self.assertEqual(len(lines), height)
        for l in lines:
            self.assertLessEqual(len(self.STRIP.sub("", l)), width, l)

    def good(self, n_run=7):
        return {"phase": "running", "modem_commit": "a" * 40, "runner_commit": "b" * 40, "updated": "2026-12-23T14:05:00Z",
                "lanes": {"cpus": 6, "cpus_used": 6, "mem_budget_mb": 20000, "mem_predicted_mb": 9000},
                "counts": {"done": 30, "runnable": 91, "passed": 28, "failed": 2, "gap": 25, "remaining": 55, "running": n_run, "error": 0},
                "signal_s": {"done": 100000, "total": 615000}, "pct": 16.3,
                "eta": {"utc": "2026-12-25T09:30:00Z", "seconds": 150000, "basis": "measured throughput"},
                "running": [{"row_id": "110D-D-wid10L-doppler-shift-m75", "pct": 55.5, "eta_utc": "2026-12-23T16:00:00Z"}] * n_run,
                "recent": [{"row_id": "110A-75L-2f-5ms-5hz", "outcome": "done", "result": "pass", "end": "2026-12-23T14:00:00Z", "wall_s": 3000}] * 8,
                "submit": {"last_attempt": "2026-12-23T14:01:00Z", "result": "ok", "queued": False, "rows": 30, "detail": "pushed abc"}}

    def test_full_80x25(self):
        for ch in (batch_status.BOX, batch_status.ASCII):
            self.check(batch_status.render(self.good(), 3, 80, 25, ch))
        text = "\n".join(batch_status.render(self.good(), 3, 80, 25, batch_status.BOX, color=False))
        for need in ("16.3%", "ETA 12-25 09:30Z", "110D-D-wid10L-doppler-shift-m75", "55.5%", "aaaaaaaaaaaa", "OK", "passed 28", "gap 25"):
            self.assertIn(need, text)

    def test_sizes(self):
        self.check(batch_status.render(self.good(2), 3, 100, 40), 100, 40)

    def test_missing_partial_and_garbage(self):
        d = Path(tempfile.mkdtemp(dir=SCRATCH if SCRATCH.exists() else None))
        self.addCleanup(shutil.rmtree, d, True)
        for content in (None, "", "{", '{"phase": "running"', "[]", "null", '{"counts": 5, "running": "x", "recent": [1, null], "pct": "n/a"}',
                        json.dumps({"phase": 3, "lanes": [], "eta": None, "submit": []})):
            f = d / "status.json"
            f.unlink(missing_ok=True)
            if content is not None:
                f.write_text(content)
            lines, _, _ = batch_status.frame(str(f))
            self.check(lines)
        self.assertIn("waiting", "\n".join(batch_status.render(None, None)))

    def test_partial_dict_and_stale(self):
        out = batch_status.render({"phase": "running"}, 99, 80, 25, batch_status.BOX, color=False)
        self.check(out)
        self.assertIn("STALE", "\n".join(out))

    def test_once_cli(self):
        d = Path(tempfile.mkdtemp(dir=SCRATCH))
        self.addCleanup(shutil.rmtree, d, True)
        (d / "status.json").write_text(json.dumps(self.good()))
        r = subprocess.run([sys.executable, "-I", str(ROOT / "conformance" / "batch_status.py"), str(d), "--once"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("16.3%", r.stdout)


def g(*a, cwd=None):
    return subprocess.run(["git", *a], capture_output=True, text=True, cwd=cwd, check=True).stdout.strip()


class Submit(Base):
    """One real batch of three rows, run once; each test works on its own copy of that state."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        SCRATCH.mkdir(parents=True, exist_ok=True)
        cls.golden_dir = Path(tempfile.mkdtemp(dir=SCRATCH))
        cls.golden = cls.golden_dir / "state"
        B.make_plan(cls.golden, BUILD, [ROWS], SECONDS, allow_dirty=True)
        p = popen_run(cls.golden, BUILD, "--cpus", 2)
        out, _ = p.communicate(timeout=RUN_TIMEOUT)
        if p.returncode != 0:
            shutil.rmtree(cls.golden_dir, ignore_errors=True)
            raise RuntimeError(f"the real batch of the submit tests ended {p.returncode}: {out[-2000:]}")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.golden_dir, ignore_errors=True)

    def setUp(self):
        super().setUp()
        self.remote = self.tmp / "remote.git"
        g("init", "-q", "--bare", str(self.remote))
        shutil.copytree(self.golden, self.state)
        self.S = B.State(self.state)
        self.st = self.S.load()
        self.co = self.tmp / "co"

    def once(self, remote=None, branch="records", **kw):
        return batch_submit.submit_once(self.S, self.st, str(remote or self.remote), branch, self.co)

    def test_push_contents_and_noop(self):
        self.assertEqual(self.once(), 0)
        files = g("ls-tree", "-r", "--name-only", "records", cwd=self.remote).split("\n")
        self.assertEqual(sorted(f for f in files if f.startswith("records/")), sorted("records/" + p.name for p in self.S.records.glob("*.json")))
        self.assertEqual(sorted(f for f in files if not f.startswith("records/")), ["SHA256SUMS", "SUMMARY.md", "ledger.jsonl", "manifest.json"])
        self.assertEqual(g("branch", "--list", cwd=self.remote).split(), ["records"])      # no other branch
        tip = g("rev-parse", "records", cwd=self.remote)
        self.assertEqual(self.once(), 0)
        self.assertEqual(g("rev-parse", "records", cwd=self.remote), tip)                   # nothing new: no commit
        m = json.loads(g("show", "records:manifest.json", cwd=self.remote))
        for k in ("modem_commit", "runner_commit", "binaries_sha256", "host"):
            self.assertIn(k, m)
        for k in ("cpu_model", "kernel", "python", "numpy"):
            self.assertIn(k, m["host"])
        self.assertEqual(len(m["records"]), 3)
        co2 = self.tmp / "co2"
        g("clone", "-q", "-b", "records", str(self.remote), str(co2))
        self.assertEqual(subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=co2).returncode, 0)

    def test_never_force_never_main(self):
        self.assertEqual(self.once(), 0)
        for bad in ("main", "master", "+records", "records:main", "refs/heads/x"):
            with self.assertRaises(SystemExit):
                batch_submit.check_branch(bad)
        # somebody else pushed to the branch: we start from their tip and add ours, history is kept
        other = self.tmp / "other"
        g("clone", "-q", "-b", "records", str(self.remote), str(other))
        (other / "NOTE").write_text("x\n")
        g("add", "NOTE", cwd=other)
        g("-c", "user.name=o", "-c", "user.email=o@o", "commit", "-q", "-m", "other", cwd=other)
        g("push", "-q", "origin", "HEAD:refs/heads/records", cwd=other)
        other_tip = g("rev-parse", "HEAD", cwd=other)
        with open(self.S.dir / "ledger.jsonl", "a") as f:
            f.write(json.dumps({"ev": "run", "t": "x"}) + "\n")
        self.assertEqual(self.once(), 0)
        log = g("log", "--format=%H", "records", cwd=self.remote).split()
        self.assertIn(other_tip, log)

    def test_offline_queues_then_pushes(self):
        gone = self.tmp / "nowhere.git"
        self.assertEqual(self.once(remote=gone), 3)
        sub = json.loads((self.state / "submit_status.json").read_text())
        self.assertEqual((sub["result"], sub["queued"]), ("queued", True))
        self.assertEqual(g("rev-list", "--count", "HEAD", cwd=self.co), "1")            # committed locally
        g("init", "-q", "--bare", str(gone))
        self.assertEqual(self.once(remote=gone), 0)
        self.assertEqual(g("rev-parse", "records", cwd=gone), g("rev-parse", "HEAD", cwd=self.co))
        self.assertEqual(json.loads((self.state / "submit_status.json").read_text())["result"], "ok")

    def test_tampered_record_blocks_submit(self):
        rec = next(self.S.records.glob("*.json"))
        rec.write_text(rec.read_text() + " ")
        self.assertEqual(self.once(), 4)
        self.assertEqual(g("branch", "--list", cwd=self.remote), "")
        self.assertEqual(json.loads((self.state / "submit_status.json").read_text())["result"], "verify-failed")

    def test_stray_file_in_records_blocks_submit(self):
        (self.S.records / "audio.wav").write_bytes(b"RIFF")
        self.assertEqual(self.once(), 4)

    def test_nothing_done_pushes_nothing(self):
        st2 = B.make_plan(self.tmp / "empty", self.build, [ROWS], SECONDS, allow_dirty=True)
        rc = batch_submit.submit_once(B.State(self.tmp / "empty"), st2, str(self.remote), "records", self.tmp / "co3")
        self.assertEqual(rc, 0)
        self.assertEqual(g("branch", "--list", cwd=self.remote), "")

    def test_cli_submit(self):
        r = cli("submit", self.state, "--remote", self.remote, "--branch", "records", "--checkout", self.co)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_run_with_watcher_submits_each_row(self):
        state2 = self.tmp / "s2"
        B.make_plan(state2, self.build, [ROWS], SECONDS, allow_dirty=True)
        p = popen_run(state2, self.build, "--cpus", 1, "--submit-remote", self.remote, "--submit-branch", "w")
        out, _ = p.communicate(timeout=RUN_TIMEOUT)
        self.assertEqual(p.returncode, 0, out)
        m = json.loads(g("show", "w:manifest.json", cwd=self.remote))
        self.assertEqual(len(m["records"]), 3)


if __name__ == "__main__":
    unittest.main()
