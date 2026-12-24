"""Temporary (never merge): one impaired 30 s run of every conformance line; digests of each audio stage and the result."""
import concurrent.futures as cf, hashlib, json, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, "conformance")
import runner_lib as R
part, parts, out = int(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 20): h.update(b)
    return h.hexdigest()

def one(job):
    row, offset = job
    base = Path(".scratch") / f"{row}-{offset}"
    shutil.rmtree(base, ignore_errors=True)
    p = subprocess.run([sys.executable, "-I", "conformance/run_line.py", row, "--seconds", "30", "--precheck", "known-bad",
                        "--snr-offset", str(offset), "--keep", "--out", str(base / "rec"), "--work", str(base / "work")],
                       capture_output=True, text=True, timeout=1500)
    rec = {}
    for f in (base / "rec").glob("*.json"):
        r = json.loads(f.read_text())
        rec = {k: r.get(k) for k in ("bits_sent", "bit_errors", "received_sha256", "result")}
    files = {str(f.relative_to(base / "work")).split("/")[-1]: sha(f) for f in sorted((base / "work").rglob("*"))
             if f.is_file() and f.suffix in (".wav", ".bin", ".raw", ".iq")}
    shutil.rmtree(base, ignore_errors=True)
    return f"{row}@{offset}", dict(exit=p.returncode, record=rec, files=files, err=p.stderr.strip()[-200:] if p.returncode not in (0, 1) else "")

jobs = [(r, o) for r in sorted(R.load_rows()) for o in (4, 12)][part::parts]
res = {}
with cf.ThreadPoolExecutor(4) as ex:
    for name, d in ex.map(one, jobs):
        res[name] = d
        print(name, d["exit"], d["record"].get("bit_errors"), d["err"], flush=True)
out.write_text(json.dumps(res, sort_keys=True, indent=1))
