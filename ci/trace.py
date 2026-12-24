"""Temporary: keep the channel WAV of one step and the receiver's debug text on it."""
import sys, shutil, subprocess, os, runpy, re, tempfile
sys.path.insert(0, "conformance")
import runner_lib as R
row, off, tag = sys.argv[1:4]; rc = R.receive
def c(plan, tools, wav, *a, **k):
    shutil.copy(wav, f"{tag}.wav"); return rc(plan, tools, wav, *a, **k)
R.receive = c
real = subprocess.run
def run(cmd, *a, **k):
    if isinstance(cmd, (list, tuple)) and str(cmd[0]).endswith("appc_rx"):
        e = dict(k.get("env") or os.environ, APPC_DEBUG="1", APPC_TURBO_DEBUG="1")
        p = real(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=e, cwd=k.get("cwd"))
        open(f"{tag}.trace", "ab").write(p.stderr)
    return real(cmd, *a, **k)
subprocess.run = run
w = tempfile.mkdtemp(dir=".")
sys.argv = ["run_line.py", row, "--seconds", "30", "--precheck", "known-bad", "--snr-offset", off, "--out", w, "--work", w + "/w"]
try: runpy.run_path("conformance/run_line.py", run_name="__main__")
except SystemExit: pass
print(tag, os.path.getsize(f"{tag}.trace") if os.path.exists(f"{tag}.trace") else "NO TRACE")
