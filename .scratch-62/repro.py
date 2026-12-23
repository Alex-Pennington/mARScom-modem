#!/usr/bin/env python3
"""Make one row's signal and keep it: build/repro.py ROW SECONDS SEED OUTDIR
Leaves OUTDIR/rx48.wav (stream), rx96.wav (file path), sent.bin."""
import sys, shutil
from pathlib import Path
R_DIR = Path(__file__).resolve().parent.parent / "conformance"
sys.path.insert(0, str(R_DIR))
import runner_lib as R
rid, secs, seed, out = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4]).resolve()
out.mkdir(parents=True, exist_ok=True)
row = R.load_rows()[rid]; plan = R.plan_row(row); tools = R.Tools(R_DIR.parent / "build")
R.MON = R.RssMonitor(None).start()
nbits = int(plan["rate_bps"] * secs) // 8 * 8
fs = R.SIM_FS["m110d_chan"]
sig, _, _ = R.transmit(plan, tools, row, nbits, seed, out, fs, {})
args, desc = R.channel_spec(row, row["snr_db"])
_, kv = R.run_m110d_chan(tools, args, seed, sig, out / "chan.wav")
R.convert_wav(out / "chan.wav", out / "rx48.wav", 48000)
R.convert_wav(out / "chan.wav", out / "rx96.wav", 9600 if plan["family"] == "appc" else fs)
with open(out / "sent.bin", "wb") as f:
    for piece in R.data_chunks(row, nbits, seed):
        f.write(piece)
for f in ("in.bin", "tx.wav", "sig.wav", "chan.wav"):
    (out / f).unlink(missing_ok=True)
R.MON.stop()
print(args, kv)
