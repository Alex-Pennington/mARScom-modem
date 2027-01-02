# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
try:
    import numpy as np
except ImportError:
    np = None
else:
    import cw62
    import cw63
    import cw63_score as s


@unittest.skipIf(np is None, 'NumPy is required by the CW63 observer')
class CrossPrediction(unittest.TestCase):
    def test_roster_and_prefix(self):
        rows = list(cw63.roster())
        self.assertEqual(len(set(rows)), 40)
        self.assertFalse({n for n, _, _ in rows} & {n for n, _, _ in cw62.roster()})
        for n, m, order in rows:
            self.assertIn((n ^ 1, m, order ^ 1), rows)
        with TemporaryDirectory() as folder:
            p = Path(folder)
            self.assertEqual(cw63.archive(p), 0)
            (p/'26143405-clean').mkdir()
            with self.assertRaises(ValueError):
                cw63.archive(p)
            (p/'26143404-clean').mkdir()
            self.assertEqual(cw63.archive(p), 2)

    def test_disjoint(self):
        a, b = s.FOLDS
        self.assertEqual(len(set(a) | set(b)), 2560)
        self.assertEqual(min(abs(i-j) for i in range(32, 96) for j in b), 65)
        self.assertEqual(int(np.min(b.reshape(20, 64)[:, 0]-a.reshape(20, 64)[:, -1])), 65)
        self.assertEqual(int(np.min(a.reshape(20, 64)[1:, 0]-b.reshape(20, 64)[:-1, -1])), 65)

    def test_prediction_without_target(self):
        t = np.arange(5120)/9600
        x = np.cos(.5+2*np.pi*(1348.6*t-45.8*t**2))
        for j in (0, 1):
            y = np.full_like(x, np.nan)
            train = s.FOLDS[1-j]
            y[train] = x[train]
            active, params, matrix, fit = s.predict(y, j)
            self.assertTrue(active)
            self.assertGreater(params[2], .999999)
            self.assertAlmostEqual(params[1], -91.6, places=4)
            np.testing.assert_allclose(fit, x[s.FOLDS[j]], atol=1.e-6)
            phase, err = s.phase_error(matrix, fit, -x[s.FOLDS[j]])
            self.assertGreater(phase, 179)
            self.assertGreater(err, 1.99)

    def test_no_in_place_training(self):
        t = np.arange(5120)/9600
        x = np.r_[np.zeros(5120), np.sin(2*np.pi*(1521*t+17*t*t)), np.ones(370)]
        original = x.copy()
        y, records = s.subtract(x, 0)
        np.testing.assert_array_equal(original, x)
        keep = np.ones(len(x), bool)
        for j, (active, _, _, _) in enumerate(records):
            self.assertTrue(active)
            idx = 5120+s.FOLDS[j]
            keep[idx] = False
            np.testing.assert_allclose(y[idx], 0, atol=1.e-6)
        np.testing.assert_array_equal(x[keep], y[keep])

    def test_bypass(self):
        for x in (np.zeros(10240), np.random.default_rng(47).normal(size=10240)):
            y, r = s.subtract(x, 0)
            np.testing.assert_array_equal(x, y)
            self.assertFalse(any(k[0] for k in r))
        with self.assertRaises(ValueError):
            s.subtract(np.ones(10239), 0)

    def test_gates(self):
        t = Counter(swept_folds=16, accurate=16)
        self.assertEqual(cw63.decision(t), 'inconclusive')
        t['corrected_exposed'] = 1
        self.assertEqual(cw63.decision(t), 'reject')
        t['corrected_supported'] = 1
        self.assertTrue(cw63.decision(t).startswith('supported'))
        for field in ('corrected_false_flips', 'corrected_false_actual', 'spurious'):
            self.assertEqual(cw63.decision(t+Counter({field: 1})), 'reject')
        t['accurate'] -= 1
        self.assertEqual(cw63.decision(t), 'reject')

    def test_damaged_choice(self):
        data = (bytes(15), (), 1800, {'first': (1, (.1, -.1))}, [(.1, .1), (.2, 0.)])
        counts = s.preferences(data, bytes(15))
        self.assertEqual((counts['false_actual'], counts['false_flips']), (0, 1))
        data = (bytes(15), (), 1800, {'local': (1, (.1, .1))}, [])
        counts = s.preferences(data, bytes(9)+b'\x01'+bytes(5))
        self.assertEqual((counts['exposed'], counts['supported']), (1, 1))
