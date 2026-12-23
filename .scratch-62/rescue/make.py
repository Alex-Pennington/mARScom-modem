#!/usr/bin/env python3
"""make.py ROW SECONDS SEED OFFSET_DB OUTDIR: rx96.wav and sent.bin at the row's SNR minus OFFSET_DB
(run_line --snr-offset's arithmetic). Diagnosis only."""
import sys, json
from pathlib import Path
R_DIR = Path(__file__).resolve().parents[2] / "conformance"
sys.path.insert(0, str(R_DIR))
import runner_lib as R
rid, secs, seed, off, out = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), Path(sys.argv[5]).resolve()
out.mkdir(parents=True, exist_ok=True)
row = R.load_rows()[rid]; plan = R.plan_row(row); tools = R.Tools(R_DIR.parent / "build")
R.MON = R.RssMonitor(None).start()
nbits = int(plan["rate_bps"] * secs) // 8 * 8
sig, _, _ = R.transmit(plan, tools, row, nbits, seed, out, 9600, {})
args, _ = R.channel_spec(row, row["snr_db"] - off)
R.run_m110d_chan(tools, args, seed, sig, out / "rx96.wav")
with open(out / "sent.bin", "wb") as f:
    for piece in R.data_chunks(row, nbits, seed):
        f.write(piece)
for f in ("in.bin", "tx.wav", "sig.wav"):
    (out / f).unlink(missing_ok=True)
R.MON.stop()
