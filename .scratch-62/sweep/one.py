#!/usr/bin/env python3
"""one.py ROW SEED OFFSET_DB SECONDS BUILD LABEL OUTDIR [stream]

One signal of a table row of Appendix C (a bare rate means 110D-C-<rate>VL-poor) at the row's SNR less OFFSET_DB, decoded by BUILD's appc_rx (the full
receiver, file path; with 'stream' the live receiver). Diagnosis only, never a conformance record.
Appends nothing: writes OUTDIR/<row>_<seed>_<offset>_<path>_<label>.json with the counts, one file per run.
A block is lost when any payload bit of it is wrong or missing. hard = lost or more than 8 turbo rounds
(both runs of a block counted)."""
import json, os, re, resource, subprocess, sys, tempfile, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "conformance"))
import runner_lib as R
rate, seed, off, secs, build, label, out = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), Path(sys.argv[5]).resolve(), sys.argv[6], Path(sys.argv[7]).resolve()
stream = len(sys.argv) > 8 and sys.argv[8] == "stream"
out.mkdir(parents=True, exist_ok=True)
rid = f"110D-C-{rate}VL-poor" if rate.isdigit() else rate
rate = re.search(r"-C-(\d+)VL-", rid)[1]
row = R.load_rows()[rid]; plan = R.plan_row(row); tools = R.Tools(build)
R.MON = R.RssMonitor(None).start()
nbits = int(plan["rate_bps"] * secs) // 8 * 8
with tempfile.TemporaryDirectory(dir=out) as td:
    w = Path(td)
    sig, _, _ = R.transmit(plan, tools, row, nbits, seed, w, 9600, {})
    args, _ = R.channel_spec(row, row["snr_db"] - off)
    R.run_m110d_chan(tools, args, seed, sig, w / "rx96.wav")
    sent = np.frombuffer(b"".join(R.data_chunks(row, nbits, seed)), np.uint8)
    rx = w / "rx96.wav"
    if stream:
        R.convert_wav(rx, w / "rx48.wav", 48000); rx = w / "rx48.wav"
    cmd = [str(build / "dsp" / "appc_rx"), "--out-dir", str(w / "o")]
    (w / "o").mkdir()
    c0 = resource.getrusage(resource.RUSAGE_CHILDREN); t0 = time.time()
    if stream:
        import wave
        with wave.open(str(rx)) as wv: pcm = wv.readframes(wv.getnframes())
        p = subprocess.run(cmd + ["--stream-48k"], input=pcm, capture_output=True, env={**os.environ, "APPC_TURBO_DEBUG": "1"})
    else:
        p = subprocess.run(cmd + [str(rx)], capture_output=True, env={**os.environ, "APPC_TURBO_DEBUG": "1"})
    wall = time.time() - t0; c1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    got = b"".join(f.read_bytes() for f in sorted((w / "o").iterdir()) if f.is_file() and f.suffix == ".bin")
    names = [f.name for f in (w / "o").iterdir()]
R.MON.stop()
got = np.frombuffer(got, np.uint8)
# info bits of one very long block: 72 frames x 256 symbols x bits per symbol x 3/4
bps = {"9600": 6, "8000": 5, "6400": 4, "4800": 3, "3200": 2}[rate]
nb = 72 * 256 * bps * 3 // 4 // 8
g = np.zeros(len(sent), np.uint8); n = min(len(sent), len(got)); g[:n] = got[:n]
bad = np.unpackbits(sent ^ g).reshape(-1)
miss = np.zeros(len(sent), bool); miss[n:] = True
full = len(sent) // nb
errs = [int(bad[b * nb * 8:(b + 1) * nb * 8].sum()) + int(miss[b * nb:(b + 1) * nb].any()) for b in range(full)]
rounds, retries, cur = {}, 0, 0
for l in p.stderr.decode(errors="replace").splitlines():
    if re.match(r"\s+round \d+:", l): cur += 1
    elif "param retry" in l: retries += 1
    else:
        m = re.match(r"turbo block (\d+):", l)
        if m: rounds[int(m[1])] = cur; cur = 0
rec = dict(row=rid, seed=seed, snr_offset_db=off, seconds=secs, path="stream" if stream else "file", label=label, rc=p.returncode,
           blocks=full, lost=sum(e > 0 for e in errs), hard=sum(errs[b] > 0 or rounds.get(b, 0) > 8 for b in range(full)),
           bits_sent=len(sent) * 8, bits_got=len(got) * 8, bit_errors=int(bad.sum()), errors_full_blocks=sum(errs), retries=retries,
           rounds=[rounds.get(b, 0) for b in range(full)], errs=errs,
           rx_cpu_s=round(c1.ru_utime + c1.ru_stime - c0.ru_utime - c0.ru_stime, 1), rx_wall_s=round(wall, 1),
           peak_child_mb=round(c1.ru_maxrss / 1024), files=len(names))
f = out / f"{rid}_{seed}_{off:g}_{rec['path']}_{label}.json"
f.write_text(json.dumps(rec) + "\n")
print(json.dumps({k: v for k, v in rec.items() if k not in ("rounds", "errs")}))
