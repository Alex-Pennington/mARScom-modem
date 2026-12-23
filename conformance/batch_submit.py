#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Submit a batch's records and its proof to a records branch (plan section 7).

  batch_submit.py once  STATE --remote URL --branch BRANCH [--checkout DIR]
  batch_submit.py watch STATE --remote URL --branch BRANCH [--checkout DIR]

`once` verifies the state (every record's sha256, every record against its table row and the
pinned commit), copies the records, `manifest.json`, `SUMMARY.md`, `ledger.jsonl` and `SHA256SUMS`
into a git checkout (default STATE/submit-checkout), commits those paths by name and pushes with
the refspec `HEAD:refs/heads/BRANCH`: never forced, never another branch. Offline, the commit
waits in the checkout and the next try pushes it. `watch` runs `once` after each finished row,
retries a failed push with back-off (30 s, doubling, up to 30 min) and does a last try when the
batch ends. It writes STATE/submit_status.json for the status screen. Exit codes: 0 pushed or
nothing to push, 3 queued (offline or rejected), 4 verify failed, 2 refused.
"""
import argparse
import fcntl
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import batch_lib as B

TOP_FILES = ("manifest.json", "SUMMARY.md", "ledger.jsonl", "SHA256SUMS")
GIT_ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="true", GIT_PAGER="cat")


def git(co, *args, timeout=180, check=False):
    r = subprocess.run(["git", "-C", str(co), *args], capture_output=True, text=True, timeout=timeout, env=GIT_ENV)
    if check and r.returncode:
        raise RuntimeError(f"git {args[0]}: {r.stderr.strip()[-300:]}")
    return r


def check_branch(branch):
    if branch in ("main", "master") or branch.startswith("+") or ":" in branch or branch.startswith("refs/") \
            or not branch.strip():
        raise SystemExit(f"refused: {branch!r} is not a records branch (never main, master, a refspec or a ref)")
    if subprocess.run(["git", "check-ref-format", "--branch", branch], capture_output=True).returncode:
        raise SystemExit(f"refused: {branch!r} is not a valid branch name")


def manifest(S, st):
    rs = B.row_states(S, st, verify_files=False)
    recs = {}
    for rid, i in rs.items():
        if i["state"] == "done":
            e = i["event"]
            recs[rid] = {"record": e["record"], "sha256": e["sha256"], "result": e["result"], "attempt": e["attempt"],
                         "start": e["start"], "end": e["end"], "wall_s": e.get("wall_s"), "rx_s": e.get("rx_s"),
                         "peak_rss_mb": e.get("peak_rss_mb"), "bit_errors": e.get("bit_errors"),
                         "max_errors": e.get("max_errors")}
    return {"schema": "mARScom-conformance-batch-manifest/1", "generated": B.utc(),
            "modem_commit": st["modem_commit"], "runner_commit": st["runner_commit"],
            "runner_sha256": st["runner_sha256"], "binaries_sha256": st["binaries"],
            "build": Path(st["build_dir"]).name, "seeds": st["seeds"], "seconds_override": st.get("seconds_override"),
            "host": st["host"], "model": st["model"],
            "rows": {"runnable": len(st["rows"]), "done": len(recs), "gaps": len(st["gaps"])},
            "records": recs, "gaps": {g["row_id"]: g["reason"] for g in st["gaps"]},
            "attempts": sum(1 for e in S.ledger() if e.get("ev") == "end")}


def write_status(S, **kw):
    cur = B.read_json(S.dir / "submit_status.json") or {}
    cur.update(kw)
    B.atomic_write(S.dir / "submit_status.json", json.dumps(cur, indent=1) + "\n")
    return cur


def submit_once(S, st, remote, branch, checkout=None, author=("conformance-batch", "conformance-batch@localhost")):
    check_branch(branch)
    fd = os.open(S.dir / "submit.lock", os.O_RDWR | os.O_CREAT)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("another submit is running")
        return 3
    try:
        return _submit(S, st, remote, branch, Path(checkout or S.dir / "submit-checkout"), author)
    finally:
        os.close(fd)


def _submit(S, st, remote, branch, co, author):
    t = B.utc()
    probs, n = B.verify(S, st)
    if probs:
        write_status(S, last_attempt=t, result="verify-failed", detail="; ".join(probs[:3]), queued=True)
        print("verify failed:", *probs[:10], sep="\n  ")
        return 4
    if not n:
        write_status(S, last_attempt=t, result="nothing-to-submit", detail="no finished row yet", queued=False)
        print("no finished row yet: nothing to submit")
        return 0
    co.mkdir(parents=True, exist_ok=True)
    if not (co / ".git").exists():
        git(co, "init", "-q", check=True)
    have_head = git(co, "rev-parse", "-q", "--verify", "HEAD").returncode == 0
    ls = git(co, "ls-remote", "--exit-code", remote, f"refs/heads/{branch}", timeout=60)
    online = ls.returncode in (0, 2)
    remote_tip = None
    if ls.returncode == 0:
        if git(co, "fetch", "-q", remote, f"refs/heads/{branch}").returncode == 0:
            remote_tip = git(co, "rev-parse", "FETCH_HEAD").stdout.strip()
            if have_head and git(co, "merge-base", "--is-ancestor", remote_tip, "HEAD").returncode == 0:
                git(co, "checkout", "-q", "-B", branch, "HEAD", check=True)
            else:                        # our checkout is only a staging area: start from the remote tip
                git(co, "checkout", "-q", "-f", "-B", branch, remote_tip, check=True)
                have_head = True
        else:
            online = False
    if not have_head:
        git(co, "symbolic-ref", "HEAD", f"refs/heads/{branch}", check=True)
    elif git(co, "symbolic-ref", "-q", "HEAD").stdout.strip() != f"refs/heads/{branch}":
        git(co, "checkout", "-q", "-B", branch, check=True)
    # the files of this submit
    paths = []
    (co / "records").mkdir(exist_ok=True)
    mf = manifest(S, st)
    for rid, r in mf["records"].items():
        dst = co / r["record"]
        if not dst.exists() or B.sha256_file(dst) != r["sha256"]:
            B.atomic_write(dst, (S.dir / r["record"]).read_bytes())
        paths.append(r["record"])
    B.atomic_write(co / "manifest.json", json.dumps(mf, indent=1, sort_keys=True) + "\n")
    B.atomic_write(co / "SUMMARY.md", B.summary_md(S, st))
    B.atomic_write(co / "ledger.jsonl", (S.ledger_path.read_bytes() if S.ledger_path.exists() else b""))
    paths += ["manifest.json", "SUMMARY.md", "ledger.jsonl"]
    sums = "".join(f"{B.sha256_file(co / p)}  {p}\n" for p in sorted(paths))
    B.atomic_write(co / "SHA256SUMS", sums)
    paths.append("SHA256SUMS")
    for p in paths:                      # only the record format and the four top files may be committed
        ok = p in TOP_FILES or (p.startswith("records/") and p.endswith(".json") and "/" not in p[8:])
        if not ok:
            raise SystemExit(f"refused: {p} is not a file a submit may carry")
    git(co, "add", "--", *paths, check=True)
    changed = git(co, "diff", "--cached", "--quiet").returncode != 0
    if changed:
        msg = (f"Conformance batch: {len(mf['records'])} of {len(st['rows'])} rows done on modem "
               f"{st['modem_commit'][:12]}\n\nrunner {st['runner_commit'][:12]}, "
               f"{sum(1 for r in mf['records'].values() if r['result'] == 'pass')} pass.\n")
        git(co, "-c", f"user.name={author[0]}", "-c", f"user.email={author[1]}", "commit", "-q", "-m", msg, "--", *paths, check=True)
    head = git(co, "rev-parse", "HEAD").stdout.strip()
    if remote_tip == head:
        write_status(S, last_attempt=t, last_ok=t, result="ok", detail="up to date", queued=False, commit=head,
                     rows=len(mf["records"]))
        print("up to date")
        return 0
    refspec = f"HEAD:refs/heads/{branch}"
    assert not refspec.startswith("+") and "+" not in refspec
    r = git(co, "push", "--porcelain", remote, refspec, timeout=300) if online else None
    if r is not None and r.returncode == 0:
        write_status(S, last_attempt=t, last_ok=t, result="ok", detail=f"pushed {head[:12]}", queued=False,
                     commit=head, rows=len(mf["records"]))
        print(f"pushed {head[:12]} to {branch}")
        return 0
    why = "offline" if r is None else "push refused: " + (r.stdout + r.stderr).strip()[-200:]
    write_status(S, last_attempt=t, result="queued", detail=why, queued=True, commit=head, rows=len(mf["records"]))
    print("queued:", why)
    return 3


def watch(S, st, remote, branch, checkout, poll=5.0, min_gap=20.0):
    ctl = S.control / "submit-exit"
    last_sig, backoff, next_try, last_try = None, 0.0, 0.0, 0.0
    while True:
        try:
            pid = int(S.lock.read_text().split()[0])
            os.kill(pid, 0)
            batch_alive = True
        except (OSError, ValueError, IndexError):
            batch_alive = False
        final = ctl.exists() or not batch_alive
        sig = sum(1 for e in S.ledger() if e.get("ev") == "end" and e.get("outcome") == "done")
        now = time.time()
        due = (sig != last_sig and now - last_try >= min_gap) or (backoff and now >= next_try)
        if due or final:
            last_try = now
            try:
                rc = submit_once(S, st, remote, branch, checkout)
            except Exception as e:                      # never let the loop die
                write_status(S, last_attempt=B.utc(), result="error", detail=str(e)[-200:], queued=True)
                rc = 3
            if rc == 0:
                last_sig, backoff = sig, 0.0
            else:
                backoff = min(1800.0, max(30.0, backoff * 2))
                next_try = now + backoff
                last_sig = sig if rc == 4 else last_sig
        if final:
            return 0
        time.sleep(poll)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=["once", "watch"])
    p.add_argument("state")
    p.add_argument("--remote", required=True)
    p.add_argument("--branch", required=True)
    p.add_argument("--checkout")
    a = p.parse_args(argv)
    S = B.State(a.state)
    st = S.load()
    if a.mode == "once":
        return submit_once(S, st, a.remote, a.branch, a.checkout)
    check_branch(a.branch)
    return watch(S, st, a.remote, a.branch, a.checkout)


if __name__ == "__main__":
    sys.exit(main())
