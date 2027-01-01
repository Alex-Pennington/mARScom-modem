# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import cw34 as d


class HeaderScope(unittest.TestCase):
    def test_flag(self):
        args = [1, 'single-fixed', 1, 1, 5000., 5000]
        self.assertTrue(d.flag(*args))
        for i, value in enumerate([0, 'nine-fixed', 2, 0, 4999.99, 5001]):
            a = args.copy()
            a[i] = value
            self.assertFalse(d.flag(*a))

    def test_controls(self):
        rows = []
        for seed in d.SEEDS:
            for wid in (0, 1):
                for k in d.KINDS:
                    outside = int(k in ('negative', 'cut'))
                    shape = 'single-fixed' if k in ('single', 'negative') else 'nine-fixed'
                    chosen = int(k == 'negative')
                    exact = 1-outside
                    raw = 17 if not wid else 83
                    rows.append(f'{seed} {wid} {k} 100 {shape} 1 {raw} {wid} 1 1 1 {outside} '
                                f'{100*outside} {chosen} 1 0 0 {exact} {exact} 1 2')
        s = d.inspect(rows)
        self.assertTrue(d.passed(s))
        s['single']['marked'] = 1
        self.assertFalse(d.passed(s))
        with self.assertRaises(ValueError):
            d.inspect(rows[1:])
