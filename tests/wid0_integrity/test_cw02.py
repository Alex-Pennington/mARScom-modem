# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import cw02 as c


class PairedChecks(unittest.TestCase):
    def test_distinct_inputs(self):
        a, b = [list(c.roster(s)) for s in c.BASES]
        self.assertEqual(len(a), 38)
        self.assertEqual(len(set(a+b)), 76)
        self.assertFalse({x[0] for x in a} & {x[0] for x in b})
        self.assertEqual(sum(o == '01' for _, _, o in a), 19)

    def test_admission(self):
        body = '1 1 0 1 7 1 1 8 1 ab'
        line = f'1 501370 3 0 1 2 {body} {body}'
        self.assertEqual(c.parse(line, '1')[1], 3)
        for bad in [line.replace(' 3 ', ' 4 '), line.replace('0 1 7', '2 1 7'),
                    line.replace('0 1 7', '0 3 7'), line.replace(' 3 0 ', ' 3 1 '),
                    line.replace(' 3 ', ' 8 '), line[:-1]]:
            with self.assertRaises(ValueError):
                c.parse(bad, '1')
        with self.assertRaises(ValueError):
            c.parse(line, '0')

    def test_refused_header(self):
        header = '1 1 2 3 7 0 0 -1 0 -'
        stock = '0 0 -1 -1 0 0 0 -1 0 -'
        line = f'1 501370 0 1 20 30 {header} {stock}'
        self.assertTrue(c.parse(line, '1')[2])
        with self.assertRaises(ValueError):
            c.parse(line.replace('7 0 0', '7 1 0'), '1')

    def test_criteria(self):
        a, b = [dict(base=n, pairs=38, net=1, errors=[], repairs=[]) for n in c.BASES]
        self.assertFalse(c.gate([a,b]))
        a['repairs'] = [c.BASES[0]]
        self.assertTrue(c.gate([a,b]))
        self.assertFalse(c.gate([a,a]))
        for field in [dict(pairs=37), dict(errors=['noise']), dict(net=0)]:
            self.assertFalse(c.gate([a, dict(b, **field)]))

    def test_bytes_and_boundary(self):
        x = c.fields('1 1 0 1 7 1 1 8 1 ab'.split())
        self.assertEqual(c.classify(x, b'\xab', 0), 'E')
        self.assertEqual(c.classify(x, b'\xaa', 0), 'W')
        self.assertEqual(c.classify(x, b'\xab', 1), 'W')
        self.assertEqual(c.classify(x[:7]+(7,)+x[8:], b'\xab', 0), 'W')
