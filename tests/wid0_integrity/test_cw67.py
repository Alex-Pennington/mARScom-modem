# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from unittest.mock import patch

import numpy as np

import cw67
from test_cw59 import example


class CompletedViews(unittest.TestCase):
    def test_disjoint(self):
        rows = list(cw67.roster())
        self.assertEqual(len(rows), 40)
        self.assertEqual(len({(n, m) for n, m, _ in rows}), 40)
        self.assertEqual({n for n, _, _ in rows}, {26144504, 26144505, 26144604, 26144605})
        for n, m, first in rows:
            self.assertIn((n ^ 1, m, first ^ 1), rows)

    def test_phase(self):
        i = np.arange(31232)
        env = np.clip(np.minimum(i-cw67.cw61.START, cw67.cw61.STOP-1-i)/96, 0., 1.)
        def sample(angle):
            x = env*np.cos(angle+2*np.pi*(1734.+120.*i/31231.)*i/9600.)
            cw67.samples({'null': np.zeros_like(x), 'nullcw': x}, 'nullcw')
        sample(.73)
        with self.assertRaises(ValueError):
            sample(2.92)

    def test_no_vote_without_concordance(self):
        x = example(15)[0]
        with (patch.object(cw67, 'proposal', return_value=(x, None)),
              patch.object(cw67, 'subtract', return_value=(None, [])),
              patch.object(cw67, 'contrast') as rank):
            self.assertIsNone(cw67.support(None, None, None, None)[1])
            rank.assert_not_called()

    def test_only_local_word(self):
        x, _, views, _ = example(14)
        y = views[0].got
        raw, adj = (-.03, .01), (.01, .02)
        with (patch.object(cw67, 'proposal', return_value=(x, y)),
              patch.object(cw67, 'subtract', return_value=(None, [])),
              patch.object(cw67, 'contrast', return_value=(([raw], [adj]), 2)) as rank):
            candidate = cw67.support(None, None, None, None)[1]
            self.assertEqual(rank.call_args.args[3], [int.from_bytes(y[5:10], 'big')])
            counts = cw67.grade(candidate, y)
            self.assertEqual((counts['raw_abstain'], counts['adjusted_support']), (1, 1))
            for truth in (x.got, y[:-1], b'Z'+y[1:]):
                counts = cw67.grade(candidate, truth)
                self.assertEqual((counts['false_flags'], counts['adjusted_false']), (1, 1))

    def test_margins(self):
        x, y = b'wrong', b'exact'
        for delta in ((.1, 1e-12), (.01, -.01), (0., .02)):
            t = cw67.grade((x, y, delta, delta), y)
            self.assertEqual((t['adjusted_abstain'], t['adjusted_support']), (1, 0))
        t = cw67.grade((x, y, (.1, .1), (-.1, -.1)), y)
        self.assertEqual(t['adjusted_false'], 1)
        with self.assertRaises(ValueError):
            cw67.grade((x, y, (.1, .1), (float('nan'), .2)), y)
