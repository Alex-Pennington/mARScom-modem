"""Temporary: digest of the transmitted, channel-output and received data of each Appendix C line (one process per step)."""
import concurrent.futures as cf, hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, "conformance")
import runner_lib as R
def child(row, off):
    d = {}
    tr, rc = R.transmit, R.receive
    def t(*a, **k):
        r = tr(*a, **k); d["tx"] = R.sha256_file(r[0]); return r
    def c(plan, tools, wav, *a, **k):
        d["channel"] = R.sha256_file(wav); return rc(plan, tools, wav, *a, **k)
    R.transmit, R.receive = t, c
    sys.argv = ["run_line.py", row, "--seconds", "30", "--precheck", "known-bad", "--snr-offset", off, "--out", os.environ["W"], "--work", os.environ["W"] + "/w"]
    import runpy
    sys.path.insert(0, "conformance")
    try: runpy.run_path("conformance/run_line.py", run_name="__main__")
    except SystemExit as e: d["exit"] = e.code
    for f in Path(os.environ["W"]).glob("*.json"):
        r = json.loads(f.read_text()); d["received"], d["errors"] = r["received_sha256"], r["bit_errors"]
    print("\n@@" + json.dumps(d))
if sys.argv[1] == "child": child(sys.argv[2], sys.argv[3]); sys.exit()
def one(j):
    with tempfile.TemporaryDirectory(dir=".") as w:
        p = subprocess.run([sys.executable, "ci/stages.py", "child", j[0], str(j[1])], env=dict(os.environ, W=w), capture_output=True, text=True)
        l = [x for x in p.stdout.splitlines() if x.startswith("@@")]
        return f"{j[0]}@{j[1]}", json.loads(l[-1][2:]) if l else {"err": p.stderr[-300:]}
J = [l.rsplit("@", 1) for l in """110B-C-3200VL-awgn@12 110B-C-3200VL-awgn@4 110B-C-4800VL-awgn@12 110B-C-4800VL-poor@12 110B-C-6400VL-poor@12
110B-C-9600VL-doppler-shift-m75@12 110B-C-9600VL-doppler-shift-p75@12 110D-C-3200VL-awgn@12 110D-C-4800VL-awgn@12 110D-C-4800VL-poor@12
110D-C-6400VL-poor@12 110D-C-8000VL-poor@12 110D-C-9600VL-doppler-shift-m75@12 110D-C-9600VL-doppler-shift-p75@12""".split()]
with cf.ThreadPoolExecutor(4) as ex: res = dict(ex.map(one, J))
Path(sys.argv[1]).write_text(json.dumps(res, indent=1, sort_keys=True)); print(len(res))
