#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Run many table rows in parallel (plan Step 3); the exit code is the gate. Nothing prompts.

  run_table.py [--edition 110A,110B,110D] [--rows GLOB[,GLOB]] [--jobs N]
               [--seconds S | --bits N] [--precheck zero|known-bad] [--sim m110d_chan|codec2]
               [--out DIR] [--list-gaps]

Each row runs as one `run_line.py` process. The summary (summary.json, summary.txt) lists every
selected row with its result. Exit code: 0 every row passed; else 2 if any row had a run error,
1 if any failed, 3 if the rest are gaps (rows with no TX/RX path).
"""
import argparse
import concurrent.futures as cf
import fnmatch
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runner_lib as R

HERE = Path(__file__).resolve().parent


def select(editions, globs):
    rows = R.load_rows()
    out = []
    for rid, row in rows.items():
        if editions and row["edition"] not in editions:
            continue
        if globs and not any(fnmatch.fnmatch(rid, g) for g in globs):
            continue
        out.append(rid)
    return out


def gap_list():
    """Every row that is not fully runnable, with the reason (whole-row gaps and partial ones)."""
    rows = R.load_rows()
    gaps = []
    for rid, row in rows.items():
        try:
            plan = R.plan_row(row)
        except R.Gap as e:
            gaps.append({"row_id": rid, "scope": "whole row", "reason": str(e)})
            continue
        for g in plan["partial_gaps"]:
            gaps.append({"row_id": rid, "scope": "partial", "reason": g})
    return gaps


def one(rid, args, extra):
    cmd = [sys.executable, "-I", str(HERE / "run_line.py"), rid, "--out", str(args.out)] + extra
    t = time.monotonic()
    p = subprocess.run(cmd, capture_output=True, text=True)
    return rid, p.returncode, p.stdout, p.stderr, time.monotonic() - t


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--edition", help="comma list of 110A,110B,110D")
    p.add_argument("--rows", help="comma list of id globs, e.g. '110B-C-*'")
    p.add_argument("--jobs", type=int, default=2)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--seconds", type=float)
    g.add_argument("--bits", type=int)
    p.add_argument("--precheck", choices=["zero", "known-bad"])
    p.add_argument("--sim", choices=sorted(R.SIM_FS), default="m110d_chan")
    p.add_argument("--data-seed", type=int, default=1)
    p.add_argument("--chan-seed", type=int, default=1)
    p.add_argument("--build")
    p.add_argument("--max-rss-mb", type=float, help="per row: fail it as a run error above this peak RSS")
    p.add_argument("--out", default=str(R.REPO / "conformance" / "runs"))
    p.add_argument("--list-gaps", action="store_true", help="print the gap list as JSON and exit")
    a = p.parse_args(argv)
    if a.list_gaps:
        print(json.dumps(gap_list(), indent=1))
        return 0
    ids = select(a.edition.split(",") if a.edition else None, a.rows.split(",") if a.rows else None)
    if not ids:
        print("no rows selected", file=sys.stderr)
        return R.EXIT_ERROR
    a.out = Path(a.out)
    a.out.mkdir(parents=True, exist_ok=True)
    extra = ["--data-seed", str(a.data_seed), "--chan-seed", str(a.chan_seed), "--sim", a.sim]
    for flag, val in (("--seconds", a.seconds), ("--bits", a.bits), ("--precheck", a.precheck), ("--build", a.build),
                      ("--max-rss-mb", a.max_rss_mb)):
        if val is not None:
            extra += [flag, str(val)]
    try:     # build the simulator once, before the jobs start, so they do not race to make it
        R.Tools(a.build or R.REPO / "build").require("m110d_chan")
    except R.RunError as e:
        print(f"RUN ERROR: {e}", file=sys.stderr)
        return R.EXIT_ERROR
    t0, results = time.monotonic(), []
    with cf.ThreadPoolExecutor(max_workers=max(1, a.jobs)) as ex:
        for rid, code, so, se, dt in ex.map(lambda r: one(r, a, extra), ids):
            line = (so.splitlines() or [""])[0]
            tag = {0: "ok", 1: "FAIL", 2: "ERROR", 3: "GAP"}.get(code, f"exit{code}")
            print(f"[{tag}] {rid} ({dt:.0f}s) {line if code in (0, 1) else se.strip()[-160:]}", flush=True)
            results.append({"row_id": rid, "exit": code, "status": tag, "wall_s": round(dt, 1),
                            "line": line, "stderr": se.strip()[-300:] if code in (2, 3) else ""})
    n = {k: sum(1 for r in results if r["exit"] == k) for k in (0, 1, 2, 3)}
    code = R.EXIT_ERROR if n[2] else R.EXIT_FAIL if n[1] else R.EXIT_GAP if n[3] else 0
    commit, dirty = R.repo_state()
    summ = {"schema": "mARScom-conformance-summary/1", "modem_commit": commit, "tree_dirty": dirty,
            "mode": a.precheck or "full", "sim": a.sim, "selected": len(ids), "pass": n[0], "fail": n[1],
            "error": n[2], "gap": n[3], "wall_s": round(time.monotonic() - t0, 1), "exit": code,
            "rows": results}
    (a.out / "summary.json").write_text(json.dumps(summ, indent=1) + "\n")
    (a.out / "summary.txt").write_text(
        f"{summ['mode']} run, simulator {a.sim}, modem {commit[:12]}{' (dirty)' if dirty else ''}\n"
        f"selected {len(ids)}: pass {n[0]}, fail {n[1]}, error {n[2]}, gap {n[3]}; wall {summ['wall_s']} s\n"
        + "".join(f"{r['status']:6} {r['row_id']}\n" for r in results))
    print((a.out / "summary.txt").read_text().splitlines()[1])
    return code


if __name__ == "__main__":
    sys.exit(main())
