# SPDX-License-Identifier: GPL-3.0-or-later
"""Fast version of the simulator check (about a minute): the chosen simulator, m110d_chan, passes;
hfchansim, as a negative control, fails.  Builds both tools from third_party/m110-modem into a
temporary directory (set TMPDIR to keep it under the worktree).

  python3 -m unittest discover -s conformance/simulator -v
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import simcheck  # noqa: E402

ROOT = HERE.parents[1]
M110 = ROOT / "third_party" / "m110-modem"


@unittest.skipUnless(shutil.which("g++") and M110.is_dir(), "needs g++ and third_party/m110-modem")
class SimulatorCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="simcheck-test-"))
        for exe, src, inc in (("m110d_chan", "m110d_chan/main.cpp", []),
                              ("hfchansim", "hfchansim/main.cpp", ["-I" + str(M110 / "src")])):
            subprocess.run(["g++", "-O2", "-std=c++17", *inc, "-o", str(cls.tmp / exe), str(M110 / src)],
                           check=True)
        cls.chan = simcheck.make_sim("m110d_chan", cls.tmp / "m110d_chan")
        cls.hf = simcheck.make_sim("hfchansim", cls.tmp / "hfchansim")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_poor_channel_statistics(self):
        r = simcheck.check_taps(self.chan, "poor", 8000, 120, 1, self.tmp)
        failed = [k for k, v in r.items() if k.startswith("pass_") and not v]
        self.assertEqual(failed, [], r)
        self.assertEqual(r["delay_samples_measured"], 16)

    def test_snr_in_3khz(self):
        for cond in ("awgn", "poor"):
            r = simcheck.check_snr(self.chan, cond, 8000, 20, 1, 10.0, self.tmp)
            self.assertLess(abs(r["error_db"]), 0.2, r)

    def test_determinism(self):
        r = simcheck.check_determinism(self.chan, 8000, self.tmp)
        self.assertTrue(r["same_seed_identical"] and r["other_seed_differs"], r)

    def test_negative_control_hfchansim_fails(self):
        # hfchansim sets noise against the whole Nyquist band and multiplies by |tap| only.
        r = simcheck.check_snr(self.hf, "awgn", 8000, 20, 1, 10.0, self.tmp)
        self.assertGreater(abs(r["error_db"]), 0.2, r)
        t = simcheck.check_taps(self.hf, "poor", 8000, 120, 1, self.tmp)
        self.assertFalse(t["pass"], t)


if __name__ == "__main__":
    unittest.main()
