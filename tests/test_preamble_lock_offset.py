#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Preamble lock does not depend on the sample a buffer starts at (issue #49).

  CONF_BUILD=DIR python3 -I tests/test_preamble_lock_offset.py     (DIR from `sh build.sh DIR`)

Needs the C++ test built in DIR/bM: `cmake --build DIR/bM --target test_preamble_lock_offset`.
Row 110D-600L-2f-2ms-1hz (2 equal Rayleigh paths 2 ms apart, 1 Hz fading, 7 dB in 3 kHz): the real
transmitter (modem_tx_wav, 600L) through m110d_chan, channel seeds 1-5 (3 of 5 lock differently
with the buffer's start on main), brought to 48 kHz. For each seed, test_preamble_lock_offset
cuts 0..19 samples (a symbol is 20) off the front and, through ModemRX's own cut and BrainDecoder,
requires the same lock (mode, multipath or not, start within half a symbol) at every offset and
the bytes sent from decode() (MMSE, AUTO) every fourth. The m110a_rx file decoder is not used: it
decodes several preamble chains and keeps the best, which is the workaround the issue names.
Skips without the build. Nothing here weakens or replaces another test.
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "conformance"))
import runner_lib as R  # noqa: E402

BUILD = Path(os.environ.get("CONF_BUILD") or ROOT / "build")
TEST_BIN = BUILD / "bM" / "test_preamble_lock_offset"
HAVE_BUILD = TEST_BIN.exists() and (BUILD / "bM/bin/modem_tx_wav").exists()
ROW = "110D-600L-2f-2ms-1hz"
SEEDS = (1, 2, 3, 4, 5)
NBYTES = 720


@unittest.skipUnless(HAVE_BUILD, "needs a build (CONF_BUILD or ./build) with test_preamble_lock_offset and modem_tx_wav")
class PreambleLockOffset(unittest.TestCase):
    def test_lock_and_bytes_invariant_to_start_offset(self):
        row = R.load_rows()[ROW]
        plan = R.plan_row(row)
        tools = R.Tools(BUILD)
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
            work = Path(tmp)
            sent = b"".join(R.data_chunks(row, NBYTES * 8, 1))
            data, tx, sig = work / "in.bin", work / "tx.wav", work / "sig.wav"
            data.write_bytes(sent)
            R._run([tools.require("modem_tx_wav"), "--mode", plan["mode"], data, tx]).check_returncode()
            R.convert_wav(tx, sig, 9600)
            spec, _ = R.channel_spec(row, row["snr_db"])
            for seed in SEEDS:
                chan, wide = work / f"chan{seed}.wav", work / f"wide{seed}.wav"
                R.run_m110d_chan(tools, spec, seed, sig, chan)
                R.convert_wav(chan, wide, 48000, remove_src=True)
                r = subprocess.run([str(TEST_BIN), "--wav", str(wide), "--expect", str(data)],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, f"seed {seed}:\n" + "\n".join(
                    l for l in r.stdout.splitlines() if "FAIL" in l or "passed" in l))


if __name__ == "__main__":
    unittest.main()
