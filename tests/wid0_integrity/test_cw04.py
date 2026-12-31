# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from array import array

import cw04 as c


class SweepSplit(unittest.TestCase):
    def test_roster(self):
        seeds = range(c.FIRST, c.FIRST+8)
        self.assertEqual(sum(len(c.roster(k)) for k in seeds), 34)
        self.assertEqual(c.roster(c.FIRST+4)[1:], c.MODES)
        self.assertEqual(c.roster(c.FIRST+7), c.MODES[::-1])
        with self.assertRaises(ValueError):
            c.roster(26125126)

    def test_mask(self):
        n = c.CUT+80
        late = array('d', [min(1., max(0., (k-c.CUT+48)/96)) for k in range(n)])
        waves = dict(dual=array('d', [0.])*n, full=array('d', [1.])*n,
                     early=array('d', [1.-x for x in late]), late=late)
        self.assertLess(c.check_audio(waves), 1e-12)
        waves['early'][c.CUT] += .01
        with self.assertRaises(ValueError):
            c.check_audio(waves)
        waves['late'][c.CUT] -= .01  # still complementary, wrong taper
        with self.assertRaises(ValueError):
            c.check_audio(waves)

    def test_end_and_target(self):
        def decode(last='41', end=120, k=7):
            payload = '41'*14+last
            return c.classify(c.FIRST, ['41'*15,
                f'0 0 1 1 0 1 1 {int(end>=0)} {end} 4 101 102 {payload}', f'{k} 3 1 1920 8832'])
        rows = dict(dual=decode(), full=decode('40'), early=decode(), late=decode('40'))
        self.assertTrue(c.localizes(rows))
        self.assertEqual(rows['full']['errors'], 1)
        for ref in (decode('40', 119), decode('40', k=9), decode('40', -1), decode('42')):
            rows['late'] = ref
            self.assertFalse(c.localizes(rows))
        self.assertEqual(decode('40', -1)['state'], 'M')
        self.assertEqual(decode('40', 119)['state'], 'W')
        self.assertEqual(decode('41', k=9)['state'], 'W')


if __name__ == '__main__':
    unittest.main()
