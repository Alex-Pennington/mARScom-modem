#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Preamble lock does not depend on the sample a buffer starts at (issue #49).

  CONF_BUILD=DIR python3 -I tests/test_preamble_lock_offset.py     (DIR from `sh build.sh DIR`)

Row 110D-600L-2f-2ms-1hz (2 equal Rayleigh paths 2 ms apart, 1 Hz fading, 7 dB in 3 kHz): the real
transmitter (modem_tx_wav, 600L) through m110d_chan with channel seeds 1-5, of which the decoder
missed 3 when the lock took the first strong single-path peak. Each channel output is decoded
with 0..8 samples cut from its front (9600 Hz: 0.104 ms each, 4 samples to a symbol, so the sweep
spans two symbols) by m110a_rx, single chain, MMSE (the default). For every seed, at every offset:
the decode succeeds with the EOM, the delivered bytes are the bytes sent, and the quality figure
stays within QUALITY_SPREAD_DB of the offset-0 decode (the same lock, not a lucky one).
Needs the build and skips without it. Nothing here weakens or replaces another test.
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "conformance"))
import runner_lib as R  # noqa: E402

BUILD = Path(os.environ.get("CONF_BUILD") or ROOT / "build")
HAVE_BUILD = (BUILD / "bM/bin/m110a_rx").exists() and (BUILD / "bM/bin/modem_tx_wav").exists()
ROW = "110D-600L-2f-2ms-1hz"
SEEDS = (1, 2, 3, 4, 5)
OFFSETS = range(0, 9)          # samples at 9600 Hz cut from the front
NBYTES = 720
QUALITY_SPREAD_DB = 1.5


def cut_front(src, dst, n):
    w = R.Wav(src)
    out = R.WavWriter(dst, w.fs)
    out.write(w.read(n, w.n))
    out.close()


@unittest.skipUnless(HAVE_BUILD, "needs a build (CONF_BUILD or ./build) with m110a_rx and modem_tx_wav")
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
                chan = work / f"chan{seed}.wav"
                R.run_m110d_chan(tools, spec, seed, sig, chan)
                ref = None
                for off in OFFSETS:
                    cut = work / "cut.wav"
                    cut_front(chan, cut, off)
                    sub = work / f"rx{seed}_{off}"
                    sub.mkdir()
                    got, st, _ = R.receive(plan, tools, cut, sub, len(sent), {})
                    tag = f"seed {seed}, {off} samples cut"
                    self.assertTrue(st.get("acquired"), tag)
                    self.assertTrue(st.get("success") and st.get("eom"), f"{tag}: {st}")
                    self.assertEqual(Path(got).read_bytes(), sent, tag)
                    q = float(st["quality_db"])
                    if ref is None:
                        ref = q
                    self.assertLessEqual(abs(q - ref), QUALITY_SPREAD_DB,
                                         f"{tag}: quality {q} dB against {ref} dB at offset 0")
                    cut.unlink()


if __name__ == "__main__":
    unittest.main()
