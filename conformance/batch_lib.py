# SPDX-License-Identifier: GPL-3.0-or-later
"""State, ledger, prediction, packing, status and verification for batch.py (the durable,
resumable full-length conformance batch). No signal processing here: rows run as run_line.py
processes (batch.py) and this module keeps the books.

State directory layout:

  state.json       the plan: rows, gaps, commits, binary hashes, model (written once by `plan`)
  ledger.jsonl     append-only events, one per line, fsynced: `start` and `end` of every attempt
  records/         the verified records, each written by temp file + rename
  attempts/        one directory per attempt (log, progress, record, kept forever)
  status.json      what batch_status.py shows (rewritten every 2 s by `run`)
  control/         drain and stop requests
  lock             flock held by the one running `batch.py run`
"""
import datetime
import fnmatch
import hashlib
import json
import os
import platform
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import runner_lib as R

SCHEMA = "mARScom-conformance-batch/1"
BINARIES = ("modem_tx_wav", "m110a_rx", "m110d_tx", "m110d_rx", "appc_tx", "appc_rx", "m110d_chan")
STREAM_BINARIES = ("m110_lan",)     # the station's live receiver of the serial rows: hashed when the plan has the stream path
STAGES = ("tx", "channel", "rx", "score")

# Fit of peak memory and wall time to signal seconds, per family: value = a + b x signal_s.
# From conformance/batch_fit.py runs on Saga at 300 s and 600 s (README, "Memory and time model").
# The shares are the fraction of a row's wall time in each stage.
MODEL = {
    "serial": {"mem_mb": [300.0, 1.75], "wall_s": [15.0, 1.25], "cpu": 1.0,
               "shares": {"tx": 0.02, "channel": 0.02, "rx": 0.95, "score": 0.01}},
    "appc": {"mem_mb": [100.0, 0.65], "wall_s": [10.0, 0.15], "cpu": 1.0,
             "shares": {"tx": 0.03, "channel": 0.05, "rx": 0.90, "score": 0.02}},
    "appd": {"mem_mb": [90.0, 0.65], "wall_s": [10.0, 0.20], "cpu": 1.0,
             "shares": {"tx": 0.02, "channel": 0.05, "rx": 0.92, "score": 0.01}},
}


# ---------------------------------------------------------------- small helpers

def utc(t=None):
    return datetime.datetime.fromtimestamp(time.time() if t is None else t, datetime.timezone.utc) \
        .strftime("%Y-%m-%dT%H:%M:%SZ")


def atomic_write(path, data):
    """Write `data` (str or bytes) to `path` through a temp file in the same directory, then rename."""
    path = Path(path)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    b = data.encode() if isinstance(data, str) else data
    with open(tmp, "wb") as f:
        f.write(b)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    try:
        fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    except OSError:
        pass


def sha256_file(p):
    return R.sha256_file(p)


def sha256_text(s):
    return hashlib.sha256(s.encode()).hexdigest()


def read_json(path, default=None):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return default


# ---------------------------------------------------------------- the state directory

class State:
    def __init__(self, d):
        self.dir = Path(d)
        self.state_json = self.dir / "state.json"
        self.ledger_path = self.dir / "ledger.jsonl"
        self.records = self.dir / "records"
        self.attempts = self.dir / "attempts"
        self.status_json = self.dir / "status.json"
        self.control = self.dir / "control"
        self.lock = self.dir / "lock"

    def load(self):
        st = read_json(self.state_json)
        if not st:
            raise SystemExit(f"{self.dir}: no state.json: run `batch.py plan` first")
        return st

    def ledger(self):
        """Every event; a half-written last line (a kill in the middle of an append) is ignored."""
        out = []
        try:
            for line in self.ledger_path.read_text().splitlines():
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
        except OSError:
            pass
        return out

    def append(self, ev):
        ev = dict(ev, t=utc())
        with open(self.ledger_path, "a") as f:
            f.write(json.dumps(ev, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())

    def last_attempt(self, events=None):
        n = {}
        for e in events if events is not None else self.ledger():
            if e.get("ev") == "start":
                n[e["row_id"]] = max(n.get(e["row_id"], 0), e["attempt"])
        return n


def binaries_digest(bins):
    return sha256_text(json.dumps(bins, sort_keys=True))


def hash_binaries(build, rx_paths=("file",)):
    t = R.Tools(build)
    names = BINARIES + (STREAM_BINARIES if "stream" in rx_paths else ())
    return {n: sha256_file(t.require(n)) for n in names}


def unit_split(unit):
    """A plan row's id is the table row's id for the file path and `<row>@stream` for the stream path.
    Returns (table row id, rx path)."""
    return (unit[:-len("@stream")], "stream") if unit.endswith("@stream") else (unit, "file")


def runner_sha256():
    h = hashlib.sha256()
    for p in sorted(HERE.glob("*.py")):
        h.update(p.name.encode() + b"\0" + p.read_bytes())
    return h.hexdigest()


def current_identity(build, rx_paths=("file",)):
    commit, dirty = R.repo_state()
    return {"modem_commit": commit, "tree_dirty": dirty,
            "runner_commit": R.git("log", "-1", "--format=%H", "--", "conformance"),
            "binaries": hash_binaries(build, rx_paths)}


def host_info():
    cpu = ""
    try:
        cpu = re.search(r"model name\s*:\s*(.*)", Path("/proc/cpuinfo").read_text()).group(1)
    except Exception:
        pass
    mem = 0
    try:
        mem = int(re.search(r"MemTotal:\s*(\d+)", Path("/proc/meminfo").read_text()).group(1)) // 1024
    except Exception:
        pass
    import numpy
    try:
        import scipy
        scipy_version = scipy.__version__
    except ImportError:          # the runner needs no scipy
        scipy_version = None
    return {"cpu_model": cpu, "kernel": platform.release(), "machine": platform.machine(),
            "cores": os.cpu_count(), "mem_total_mb": mem, "python": platform.python_version(),
            "numpy": numpy.__version__, "scipy": scipy_version}


# ---------------------------------------------------------------- plan

def expected_bits(row, plan, seconds=None):
    rate = plan["rate_bps"]
    if seconds is not None:
        return int(rate * seconds) // 8 * 8
    n = (rate * R.default_duration_s(row)) // 8 * 8
    if (row.get("min_bits") or 0) > n:
        raise ValueError(f"{row['id']}: min_bits {row['min_bits']} is above rate x duration {n}: "
                         "run_line.py cannot make a full-length record of it")
    return n


def predict(family, signal_s, model=MODEL):
    m = model[family if family in model else "serial"]
    return {"pred_mem_mb": round(m["mem_mb"][0] + m["mem_mb"][1] * signal_s, 1),
            "pred_wall_s": round(m["wall_s"][0] + m["wall_s"][1] * signal_s, 1), "cpu": m["cpu"]}


def make_plan(state_dir, build, rows_glob=None, seconds=None, allow_dirty=False, model=MODEL,
              rx_paths=("file",)):
    """Write state.json for the rows selected; idempotent for the same identity, an error otherwise.
    rx_paths: ("file",) is the file decoders only (the plan is then what it always was); with "stream"
    each row is also planned as a unit `<row>@stream` that runs the station's live receivers."""
    S = State(state_dir)
    rx_paths = tuple(p for p in R.RX_PATHS if p in rx_paths)
    ident = current_identity(build, rx_paths)
    if ident["tree_dirty"] and not allow_dirty:
        raise SystemExit("the working tree has uncommitted changes: commit them, or pass --allow-dirty "
                         "(the records then say tree_dirty and `verify` fails them)")
    rows, gaps = [], []
    for rid, row in R.load_rows().items():
        if rows_glob and not any(fnmatch.fnmatch(rid, g) for g in rows_glob):
            continue
        try:
            plan = R.plan_row(row)
        except R.Gap as e:
            gaps.append({"row_id": rid, "edition": row["edition"], "table": row["table"], "reason": str(e)})
            continue
        bits = expected_bits(row, plan, seconds)
        sig = bits / plan["rate_bps"]
        for path in rx_paths:
            rows.append({"row_id": rid if path == "file" else rid + "@stream",
                         **({} if path == "file" else {"table_row": rid, "rx_path": path}),
                         "edition": row["edition"], "table": row["table"], "family": plan["family"],
                         "rate_bps": plan["rate_bps"], "signal_s": round(sig, 3), "bits": bits,
                         "partial_gaps": plan["partial_gaps"], **predict(plan["family"], sig, model)})
    rows.sort(key=lambda r: (-r["pred_wall_s"], -r["pred_mem_mb"], r["row_id"]))   # longest first
    new = {"schema": SCHEMA, "created": utc(), "build_dir": str(Path(build).resolve()),
           "seeds": {"data": 1, "channel": 1}, "seconds_override": seconds, "allow_dirty": bool(allow_dirty),
           "modem_commit": ident["modem_commit"], "runner_commit": ident["runner_commit"],
           "runner_sha256": runner_sha256(), "tree_dirty": ident["tree_dirty"], "binaries": ident["binaries"],
           "host": host_info(), "model": model, "rows": rows, "gaps": gaps}
    if rx_paths != ("file",):
        new["rx_paths"] = list(rx_paths)
    old = read_json(S.state_json)
    if old:
        same = all(old.get(k) == new[k] for k in ("modem_commit", "runner_commit", "binaries", "seconds_override"))
        same = same and old.get("rx_paths", ["file"]) == new.get("rx_paths", ["file"])
        if not same or [r["row_id"] for r in old["rows"]] != [r["row_id"] for r in rows]:
            raise SystemExit(f"{S.dir} already holds a plan for modem {old['modem_commit'][:12]}, runner "
                             f"{old['runner_commit'][:12]}: one state directory never mixes commits; use a new one")
        return old
    S.dir.mkdir(parents=True, exist_ok=True)
    for d in (S.records, S.attempts, S.control):
        d.mkdir(exist_ok=True)
    atomic_write(S.state_json, json.dumps(new, indent=1) + "\n")
    return new


def check_identity(S, st, build):
    """The state's pinned commits and binary hashes must equal the checkout and build in use now."""
    ident = current_identity(build, st.get("rx_paths", ["file"]))
    bad = []
    for k in ("modem_commit", "runner_commit", "binaries"):
        if ident[k] != st[k]:
            bad.append(k)
    if runner_sha256() != st["runner_sha256"]:
        bad.append("runner_sha256")
    return bad


# ---------------------------------------------------------------- record checks

def record_name(row_id, cls, st):
    """The record's file name for a plan row's id (see unit_split): a stream record's has R.STREAM_SUFFIX."""
    table_row, path = unit_split(row_id)
    return (f"{table_row}__{cls}__d{st['seeds']['data']}c{st['seeds']['channel']}"
            f"{R.STREAM_SUFFIX if path == 'stream' else ''}.json")


def check_record(rec, row_entry, st, text=None):
    """Strict check of one record against its table row and the pinned plan. Returns problems."""
    P = []
    rows = R.load_rows()
    rid, path = unit_split(row_entry["row_id"])
    row = rows[rid]
    if (rec.get("rx_path") or "file") != path:
        P.append(f"rx_path {rec.get('rx_path')!r}: want {path!r}")
    plan = R.plan_row(row)
    short = st.get("seconds_override") is not None
    if rec.get("schema") != R.SCHEMA:
        P.append(f"schema {rec.get('schema')!r}")
    if rec.get("row_id") != rid or rec.get("edition") != row["edition"] or rec.get("table") != row["table"]:
        P.append("row id, edition or table differ from the table row")
    want_cls = "short-run" if short else "conformance"
    if rec.get("record_class") != want_cls or bool(rec.get("conformance")) != (not short):
        P.append(f"record_class {rec.get('record_class')!r}, conformance {rec.get('conformance')!r}: "
                 f"want {want_cls!r}")
    if rec.get("rate_bps") != plan["rate_bps"] or rec.get("interleaver") != row["interleaver"]:
        P.append("rate or interleaver differ from the table row")
    if rec.get("seeds") != st["seeds"]:
        P.append(f"seeds {rec.get('seeds')} != {st['seeds']}")
    m = rec.get("modem") or {}
    if m.get("commit") != st["modem_commit"]:
        P.append(f"modem commit {str(m.get('commit'))[:12]} is not the pinned {st['modem_commit'][:12]}")
    if m.get("tree_dirty") and not st.get("allow_dirty"):
        P.append("record made from a dirty tree")
    sim = rec.get("simulator") or {}
    if sim.get("name") != "m110d_chan":
        P.append(f"simulator {sim.get('name')!r}, want m110d_chan")
    nbits = expected_bits(row, plan, st.get("seconds_override"))
    if rec.get("bits_sent") != nbits or (rec.get("data") or {}).get("bits") != nbits:
        P.append(f"bits_sent {rec.get('bits_sent')} != expected {nbits}")
    dur = rec.get("duration") or {}
    if short != (dur.get("override") is not None):
        P.append("duration.override does not match the plan")
    if not short and not dur.get("full_length"):
        P.append("not a full-length record")
    pl = rec.get("pass_line") or {}
    if row["kind"] != "sync":
        if pl.get("max_ber") != row["max_ber"] or pl.get("max_errors") != R.pass_line_errors(row["max_ber"], nbits):
            P.append("pass line differs from the table row")
        want = "pass" if (rec.get("receiver", {}).get("acquired") and rec.get("bit_errors", 1 << 60) <= pl.get("max_errors", -1)) else "fail"
    else:
        al = rec.get("alignment") or {}
        r = rec.get("receiver") or {}
        want = "pass" if (r.get("acquired") and r.get("eom") and al.get("missing_bits") == 0 and al.get("extra_bits") == 0) else "fail"
    if rec.get("result") != want:
        P.append(f"result {rec.get('result')!r} does not follow from the errors and the pass line (want {want!r})")
    if rec.get("run_status") != "complete":
        P.append(f"run_status {rec.get('run_status')!r}")
    if text is not None:
        if "/home/" in text or "/Users/" in text:
            P.append("record names a local home directory")
        if len(text) > 1 << 20:
            P.append("record over 1 MiB")
    return P


# ---------------------------------------------------------------- row status from the ledger

def end_events(events):
    out = {}
    for e in events:
        if e.get("ev") == "end":
            out.setdefault(e["row_id"], []).append(e)
    return out


def row_states(S, st, events=None, verify_files=True):
    """{row_id: {'state': done|gap|pending|error, 'event':..., 'problems':[...]}} for runnable rows.
    A row is done only if its last `done` end event names a record in records/ whose sha256 matches
    and whose commits and binaries are the plan's."""
    events = S.ledger() if events is None else events
    ends = end_events(events)
    bd = binaries_digest(st["binaries"])
    out = {}
    for r in st["rows"]:
        evs = ends.get(r["row_id"], [])
        done = [e for e in evs if e["outcome"] == "done"]
        info = {"state": "pending", "event": None, "problems": [], "attempts": len(evs)}
        if done:
            e = done[-1]
            info["event"] = e
            p = S.dir / e["record"]
            if (e.get("modem_commit"), e.get("runner_commit"), e.get("binaries_sha256")) != \
                    (st["modem_commit"], st["runner_commit"], bd):
                info["problems"].append("done under other commits or binaries")
            elif verify_files:
                if not p.exists():
                    info["problems"].append("record file missing")
                elif sha256_file(p) != e["sha256"]:
                    info["problems"].append("record sha256 differs from the ledger")
            info["state"] = "done" if not info["problems"] else "pending"
        elif evs and evs[-1]["outcome"] == "error":
            info["state"] = "error"
        out[r["row_id"]] = info
    return out


def verify(S, st, check_files=True):
    """Recompute every record's sha256 and check each record against its table row and the pinned
    commit. Returns a list of problems (empty: all good) and the number of records checked."""
    problems, n = [], 0
    rs = row_states(S, st)
    by_id = {r["row_id"]: r for r in st["rows"]}
    expected = set()
    for rid, info in rs.items():
        if not info["event"]:
            continue
        for p in info["problems"]:
            problems.append(f"{rid}: {p}")
        expected.add(Path(info["event"]["record"]).name)
        if info["state"] != "done":
            continue
        e = info["event"]
        path = S.dir / e["record"]
        text = path.read_text()
        try:
            rec = json.loads(text)
        except ValueError as ex:
            problems.append(f"{rid}: record is not JSON ({ex})")
            continue
        n += 1
        if path.name != record_name(rid, "short-run" if st.get("seconds_override") is not None else "conformance", st):
            problems.append(f"{rid}: record file name {path.name} is not the record format name")
        for p in check_record(rec, by_id[rid], st, text):
            problems.append(f"{rid}: {p}")
    if S.records.exists():
        for f in sorted(S.records.iterdir()):
            if f.name not in expected and not f.name.startswith("."):
                problems.append(f"records/{f.name}: not a verified record of this state")
            elif f.name.startswith("."):
                problems.append(f"records/{f.name}: leftover temp file")
    return problems, n


# ---------------------------------------------------------------- packing

def pick_next(pending, running, now, cpus, mem_budget_mb):
    """Choose the next row to start, or None.

    pending: rows in priority order (longest first), each with pred_mem_mb, pred_wall_s, cpu.
    running: dicts with mem_mb, cpu, end_est (same clock as `now`).
    A row starts when its CPUs and its predicted memory fit. If the first row is held back by
    memory, a later row may go only if it fits now and is predicted to end before the first row
    could start (so the big rows are never starved). A row bigger than the whole budget runs alone."""
    if not pending:
        return None
    used_cpu = sum(r["cpu"] for r in running)
    used_mem = sum(r["mem_mb"] for r in running)

    def fits_now(r):
        return used_cpu + r["cpu"] <= cpus + 1e-9 and (used_mem + r["pred_mem_mb"] <= mem_budget_mb or not running)

    head = pending[0]
    if fits_now(head):
        return head
    if used_cpu + head["cpu"] > cpus + 1e-9:
        return None                       # no free CPU: nothing can start
    # head waits for memory: when does enough of the running rows' memory come back?
    t_head, freed = None, 0.0
    for r in sorted(running, key=lambda r: r["end_est"]):
        freed += r["mem_mb"]
        if used_mem - freed + head["pred_mem_mb"] <= mem_budget_mb:
            t_head = r["end_est"]
            break
    for r in pending[1:]:
        if fits_now(r) and (t_head is None or now + r["pred_wall_s"] <= t_head):
            return r
    return None


# ---------------------------------------------------------------- progress and status

def row_pct(prog, pred_wall_s, shares, elapsed_s):
    """Fraction (0..1) of a running row done, from its progress file: the shares of the finished
    stages, the time in the current stage against its predicted time, and in the scoring stage the
    bits the scorer has counted."""
    if not prog:
        return min(0.99, elapsed_s / pred_wall_s) if pred_wall_s else 0.0
    stage = prog.get("stage")
    if stage == "done":
        return 1.0
    if stage == "score" and prog.get("bits_total"):
        f = min(1.0, prog.get("bits_scored", 0) / prog["bits_total"])
        return min(0.995, (1 - shares["score"]) + shares["score"] * f)
    if stage in STAGES:
        base = sum(shares[s] for s in STAGES[:STAGES.index(stage)])
        cur = shares[stage] * pred_wall_s
        frac = min(0.98, prog.get("stage_s", 0) / cur) if cur > 0 else 0.0
        return min(0.99, base + shares[stage] * frac)
    return 0.0


def row_eta_s(pct, elapsed_s, pred_wall_s):
    if pct >= 0.15:
        return max(0.0, elapsed_s * (1 - pct) / pct)
    return max(0.0, pred_wall_s - elapsed_s)


def compute_status(S, st, running, phase, inv, cpus, mem_budget_mb, now=None):
    """The dict written to status.json. `running`: list of dicts with row_id, attempt, start_unix,
    progress (dict or None), pred_*; `inv`: {'t0': unix, 'units_done': predicted lane-seconds of rows
    finished since this invocation began}."""
    now = time.time() if now is None else now
    events = S.ledger()
    rs = row_states(S, st, events, verify_files=False)
    byid = {r["row_id"]: r for r in st["rows"]}
    done = [i for i in rs.values() if i["state"] == "done"]
    passed = sum(1 for i in done if i["event"].get("result") == "pass")
    failed = len(done) - passed
    run_ids = {r["row_id"] for r in running}
    shares_of = lambda fam: st["model"].get(fam, st["model"]["serial"])["shares"]
    rrows, units_run, rem_run = [], 0.0, 0.0
    for r in running:
        row = byid[r["row_id"]]
        el = max(0.0, now - r["start_unix"])
        pct = row_pct(r.get("progress"), row["pred_wall_s"], shares_of(row["family"]), el)
        eta = row_eta_s(pct, el, row["pred_wall_s"])
        units_run += pct * row["pred_wall_s"]
        rem_run += (1 - pct) * row["pred_wall_s"]
        p = r.get("progress") or {}
        rrows.append({"row_id": r["row_id"], "attempt": r["attempt"], "pct": round(100 * pct, 1),
                      "eta_s": round(eta), "eta_utc": utc(now + eta), "stage": p.get("stage", "start"),
                      "elapsed_s": round(el), "signal_s": row["signal_s"], "mem_mb": r.get("mem_mb"),
                      "peak_rss_mb": p.get("peak_rss_mb")})
    pending = [r for r in st["rows"] if rs[r["row_id"]]["state"] != "done" and r["row_id"] not in run_ids]
    rem_pend = sum(r["pred_wall_s"] for r in pending)
    sig_total = sum(r["signal_s"] for r in st["rows"])
    sig_done = sum(byid[rid]["signal_s"] for rid, i in rs.items() if i["state"] == "done")
    sig_run = sum(byid[x["row_id"]]["signal_s"] * x["pct"] / 100 for x in rrows)
    el_inv = max(0.0, now - inv["t0"])
    units = inv["units_done"] + units_run
    thr = units / el_inv if el_inv >= 120 and units > 0 else None     # lane-seconds of prediction per second
    remaining = rem_run + rem_pend
    lanes = thr if thr else max(1.0, min(cpus, len(running) + len(pending)) if (running or pending) else 1.0)
    eta_all = remaining / lanes if remaining > 0 else 0.0
    events_end = [e for e in events if e.get("ev") == "end" and e["outcome"] in ("done", "error", "interrupted", "gap")]
    recent = [{"row_id": e["row_id"], "outcome": e["outcome"], "result": e.get("result"), "end": e.get("end"),
               "wall_s": e.get("wall_s")} for e in events_end[-8:]][::-1]
    sub = read_json(S.dir / "submit_status.json") or {}
    return {"schema": "mARScom-conformance-batch-status/1", "updated": utc(now), "updated_unix": round(now, 1),
            "phase": phase, "modem_commit": st["modem_commit"], "runner_commit": st["runner_commit"],
            "short_run": st.get("seconds_override"),
            "lanes": {"cpus": cpus, "cpus_used": round(sum(r.get("cpu", 1) for r in running), 1),
                      "mem_budget_mb": mem_budget_mb, "mem_predicted_mb": round(sum(r.get("mem_mb") or 0 for r in running))},
            "counts": {"rows": len(st["rows"]) + len(st["gaps"]), "runnable": len(st["rows"]), "done": len(done),
                       "passed": passed, "failed": failed, "gap": len(st["gaps"]), "running": len(running),
                       "remaining": len(pending), "error": sum(1 for i in rs.values() if i["state"] == "error"),
                       "interrupted_attempts": sum(1 for e in events_end if e["outcome"] == "interrupted")},
            "signal_s": {"done": round(sig_done + sig_run, 1), "total": round(sig_total, 1)},
            "pct": round(100 * (sig_done + sig_run) / sig_total, 2) if sig_total else 100.0,
            "pred_pct": round(100 * (1 - remaining / max(1e-9, sum(r["pred_wall_s"] for r in st["rows"]))), 2)
            if st["rows"] else 100.0,
            "eta": {"seconds": round(eta_all), "utc": utc(now + eta_all) if remaining > 0 else None,
                    "basis": "measured throughput" if thr else "predicted"},
            "running": sorted(rrows, key=lambda x: -x["eta_s"]), "recent": recent, "submit": sub}


# ---------------------------------------------------------------- summary page (plan section 7)

def summary_md_paths(S, st):
    """The summary of a plan with both receive paths: one line per table row, the file and the stream
    result side by side, and a mark where they differ."""
    rs = row_states(S, st, verify_files=False)
    rows_all = R.load_rows()
    paths = st["rx_paths"]
    lines = ["# MIL-STD-188-110 conformance: simulator records, one per table row and receive path", "",
             f"- Modem commit: `{st['modem_commit']}`", f"- Runner commit: `{st['runner_commit']}`",
             f"- Seeds: data {st['seeds']['data']}, channel {st['seeds']['channel']}",
             f"- Receive paths: {', '.join(paths)} (file: the file decoders; stream: the station's live receivers)",
             ("- **Short run** (`--seconds %s`): not conformance records" % st["seconds_override"])
             if st.get("seconds_override") is not None else "- Full length: every record is a conformance record",
             ""]
    byid = {r["row_id"]: r for r in st["rows"]}
    gapid = {g["row_id"]: g for g in st["gaps"]}
    unit = lambda rid, path: rid if path == "file" else rid + "@stream"
    counts = []
    for path in paths:
        mine = [r["row_id"] for r in st["rows"] if unit_split(r["row_id"])[1] == path]
        done = [rs[u] for u in mine if rs[u]["state"] == "done"]
        npass = sum(1 for i in done if i["event"].get("result") == "pass")
        counts.append(f"{path}: pass {npass}, fail {len(done) - npass}, not yet run {len(mine) - len(done)}")
    nrun = len({unit_split(r["row_id"])[0] for r in st["rows"]})
    lines += [f"Rows: {nrun + len(st['gaps'])}. Runnable {nrun}; " + "; ".join(counts) +
              f". Gaps (no TX/RX path, not run): {len(st['gaps'])}.", "",
              "| Row | Table row | Rate | Signal | " + " | ".join(f"{p.capitalize()} result | {p.capitalize()} errors / allowed | "
                                                                    f"{p.capitalize()} EOM" for p in paths)
              + " | Paths differ | Records |",
              "|---|---|---|---|" + "---|---|---|" * len(paths) + "---|---|"]
    differ = []
    for rid, row in rows_all.items():
        if rid not in gapid and unit(rid, "file") not in byid and unit(rid, paths[0]) not in byid:
            continue
        if rid in gapid:
            lines.append(f"| {rid} | {row['table']} | {row['rate_bps'] or ''} | | GAP | | | "
                         + " | | |" * (len(paths) - 1) + f" | not run: {gapid[rid]['reason']} |")
            continue
        r = byid[unit(rid, paths[0])]
        cells, res, links = [], [], []
        for path in paths:
            u = unit(rid, path)
            i = rs[u]
            if i["state"] == "done":
                e = i["event"]
                res.append(e["result"])
                cells += [f"**{e['result'].upper()}**", f"{e.get('bit_errors')} / {e.get('max_errors')}",
                          {True: "yes", False: "no", None: ""}[e.get("eom")]]
                links.append(f"[{path}]({e['record']})")
            else:
                res.append(None)
                cells += ["error, retry pending" if i["state"] == "error" else "not run yet", "", ""]
        d = "" if None in res or len(set(res)) == 1 else "**DIFFER**"
        if d:
            differ.append(rid)
        lines.append(f"| {rid} | {r['table']} | {r['rate_bps']} | {r['signal_s']:g} s | " + " | ".join(cells)
                     + f" | {d} | {' '.join(links)} |")
    lines += ["", f"Lines where the paths differ: {len(differ)}" + (": " + ", ".join(differ) if differ else "") ]
    parts = [(r["row_id"], g) for r in st["rows"] if unit_split(r["row_id"])[1] == "file" for g in r["partial_gaps"]]
    if parts:
        lines += ["", "## Partial gaps (the 3 kHz part ran; these parts did not)", ""]
        lines += [f"- {rid}: {g}" for rid, g in parts]
    return "\n".join(lines) + "\n"


def summary_md(S, st):
    if st.get("rx_paths", ["file"]) != ["file"]:
        return summary_md_paths(S, st)
    rs = row_states(S, st, verify_files=False)
    rows_all = R.load_rows()
    lines = ["# MIL-STD-188-110 conformance: simulator records, one per table row", "",
             f"- Modem commit: `{st['modem_commit']}`", f"- Runner commit: `{st['runner_commit']}`",
             f"- Seeds: data {st['seeds']['data']}, channel {st['seeds']['channel']}",
             ("- **Short run** (`--seconds %s`): not conformance records" % st["seconds_override"])
             if st.get("seconds_override") is not None else "- Full length: every record is a conformance record",
             ""]
    done = [i for i in rs.values() if i["state"] == "done"]
    npass = sum(1 for i in done if i["event"].get("result") == "pass")
    lines += [f"Rows: {len(st['rows']) + len(st['gaps'])}. Runnable {len(st['rows'])}: "
              f"pass {npass}, fail {len(done) - npass}, not yet run {len(st['rows']) - len(done)}. "
              f"Gaps (no TX/RX path, not run): {len(st['gaps'])}.", "",
              "| Row | Table row | Rate | Signal | Result | Errors / allowed | Record |", "|---|---|---|---|---|---|---|"]
    byid = {r["row_id"]: r for r in st["rows"]}
    gapid = {g["row_id"]: g for g in st["gaps"]}
    for rid, row in rows_all.items():
        if rid not in byid and rid not in gapid:
            continue
        if rid in gapid:
            lines.append(f"| {rid} | {row['table']} | {row['rate_bps'] or ''} | | GAP | | not run: {gapid[rid]['reason']} |")
            continue
        r, i = byid[rid], rs[rid]
        if i["state"] == "done":
            e = i["event"]
            lines.append(f"| {rid} | {r['table']} | {r['rate_bps']} | {r['signal_s']:g} s | **{e['result'].upper()}** | "
                         f"{e.get('bit_errors')} / {e.get('max_errors')} | [{Path(e['record']).name}]({e['record']}) |")
        else:
            note = "error, retry pending" if i["state"] == "error" else "not run yet"
            lines.append(f"| {rid} | {r['table']} | {r['rate_bps']} | {r['signal_s']:g} s | {note} | | |")
    parts = [(r["row_id"], g) for r in st["rows"] for g in r["partial_gaps"]]
    if parts:
        lines += ["", "## Partial gaps (the 3 kHz part ran; these parts did not)", ""]
        lines += [f"- {rid}: {g}" for rid, g in parts]
    return "\n".join(lines) + "\n"
