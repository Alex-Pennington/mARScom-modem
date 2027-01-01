# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import id05 as t

TRUTH = b'X'
BASE = t.parse('0 8 9 0 0 -1 0 0 0 1 1944 1 0 0 7 0 0 0 -1 0 3 1 8856 nine-fixed -', '0')
PASS = t.parse('1 8 9 1 1 17 2 0 2 17 2 0 17 0 0 1 1944 1 0 1 7 17 1 1 8 1 2 0 8856 nine-fixed 58', '1')


class TestID05(unittest.TestCase):
    def test_roster(self):
        a, b = [list(t.roster(i)) for i in (0, 1)]
        for i, group in enumerate((a, b)):
            self.assertEqual({n for n, _, _ in group}, set(range(26126904+i*100, 26126908+i*100)))
            self.assertEqual(32, len({(n, m) for n, m, _ in group}))
            self.assertEqual(16, sum(o == '10' for _, _, o in group))
        self.assertFalse({n for n, _, _ in a} & {n for n, _, _ in b})

    def test_geometry(self):
        self.assertTrue(t.agree([(0, 2, 17), (2, 0, 17)], 17))
        for f in ([], [(0, 0, 17)], [(0, 1, 17), (2, 0, 17)], [(0, 2, 17), (1, 1, 17)],
                  [(1, 0, 17), (1, 0, 17)], [(0, 1, 16), (1, 0, 17)]):
            self.assertFalse(t.agree(f, 17))
        self.assertFalse(t.agree(PASS.frames, 0))

    def test_true_end_corrupt_bytes_or_wrong_end(self):
        self.assertEqual('ME', t.assess('early', TRUTH, BASE, PASS))
        for data in (dict(got=b'Y'), dict(end=7), dict(lock=4248), dict(votes=3)):
            with self.assertRaises(ValueError):
                t.assess('early', TRUTH, BASE, PASS._replace(r=PASS.r._replace(**data)))

    def test_protections(self):
        for mode in ('cut', 'us', 'one', 'null', 'nullcw'):
            with self.assertRaises(ValueError):
                t.assess(mode, TRUTH, BASE, PASS)
        good = BASE._replace(r=PASS.r)
        self.assertEqual('EE', t.assess('one', TRUTH, good, good))
        with self.assertRaises(ValueError):
            t.assess('dual', TRUTH, good, BASE)
        with self.assertRaises(ValueError):
            t.assess('dual', TRUTH, good, PASS)
        with self.assertRaises(ValueError):
            t.assess('null', TRUTH, BASE, BASE)

    def test_forged_votes(self):
        with self.assertRaises(ValueError):
            t.parse('1 8 9 1 1 17 2 0 2 17 1 0 17 0 0 1 1944 1 0 1 7 17 1 1 8 1 2 0 8856 nine-fixed 58', '1')
