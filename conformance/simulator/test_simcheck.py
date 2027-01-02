# SPDX-License-Identifier: GPL-3.0-or-later
"""Fast version of the simulator check (about a minute): the chosen simulator, m110d_chan, passes;
hfchansim fades with complex taps and passes the tap checks, its SNR still fails, and a fixture of
magnitude-only taps is the negative control for the tap checks.  Builds both tools from third_party/m110-modem into a
temporary directory (set TMPDIR to keep it under the worktree).

  python3 -m unittest discover -s conformance/simulator -v
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import simcheck  # noqa: E402

ROOT = HERE.parents[1]
M110 = ROOT / "third_party" / "m110-modem"


class MagnitudeOnlyFixture:
    """A simulator whose fading taps are real: fixtures/magnitude_only_taps.npy holds two fixed Rayleigh
    magnitude series (100 Hz, 130 s, two-sigma Doppler 1 Hz before the magnitude was taken), applied to the
    real signal as gain(t) x[n] and gain(t) x[n - delay]. This is what hfchansim did before its taps went
    complex; the committed taps keep the negative control independent of hfchansim's source."""
    name = "magnitude_only_fixture"
    RATE = 100.0

    def __init__(self):
        self.taps = np.load(HERE / "fixtures" / "magnitude_only_taps.npy").astype(float)

    def run(self, x, fs, paths, snr_db, seed, work):
        assert paths and snr_db is None
        t = np.arange(len(x)) / fs
        tt = np.arange(self.taps.shape[1]) / self.RATE
        assert t[-1] <= tt[-1], "the fixture holds 130 s"
        g0, g1 = (np.interp(t, tt, g) for g in self.taps)
        d = int(round(paths[1][0] * 1e-3 * fs))
        xd = np.concatenate([np.zeros(d), x[: len(x) - d]])
        return (g0 * x + g1 * xd) / np.sqrt(2)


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
        # hfchansim sets noise against the whole Nyquist band (its SNR is still wrong); the
        # assertion stays as it was when hfchansim also multiplied by |tap|.
        r = simcheck.check_snr(self.hf, "awgn", 8000, 20, 1, 10.0, self.tmp)
        self.assertGreater(abs(r["error_db"]), 0.2, r)

    def test_negative_control_magnitude_only_taps_fail(self):
        # Real (magnitude-only) taps fail the circularity and Doppler checks, by name.
        t = simcheck.check_taps(MagnitudeOnlyFixture(), "poor", 8000, 120, 1, self.tmp)
        self.assertFalse(t["pass_circular"], t)
        self.assertFalse(t["pass_doppler"], t)
        self.assertFalse(t["pass"], t)

    def test_hfchansim_taps_are_complex(self):
        # hfchansim fades with complex taps (issue #1): the tap checks pass. On main, which took
        # abs(tap), this fails on pass_circular and pass_doppler.
        t = simcheck.check_taps(self.hf, "poor", 8000, 120, 1, self.tmp)
        failed = [k for k, v in t.items() if k.startswith("pass_") and not v]
        self.assertEqual(failed, [], t)
        self.assertTrue(t["pass"], t)


if __name__ == "__main__":
    unittest.main()
