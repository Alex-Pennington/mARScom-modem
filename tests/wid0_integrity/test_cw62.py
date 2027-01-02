# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import cw61
import cw62


def trace(q=.29, alt=1, first=15, second=8, final=0, tag='1 1 -12 1'):
    words = f'{first} {second} {final}'
    return ['']*4 + ['0 .41 1 0 4 4 4', f'0 {q} {alt} {int(q < .25)} {words}',
                     'local 1', '0 .29 1 0 1 2 3', 'observer 0', f'recovery62 1 {tag} {words}']


class Recovery(unittest.TestCase):
    def test_schedule(self):
        rows = list(cw62.roster())
        self.assertEqual(len(rows), 40)
        self.assertEqual({r[0] for r in rows}, {26143204, 26143205, 26143304, 26143305})
        self.assertFalse(set(rows) & set(cw61.roster()))
        for i, (n, m, arm) in enumerate(rows):
            self.assertIn((n ^ 1, m, arm ^ 1), rows)
            if m in cw62.BYPASS:
                self.assertIn((n, cw62.BYPASS[m]), [x[:2] for x in rows[:i]])

    def test_call(self):
        self.assertEqual(cw62.recovery(trace()), (.29, 1, 1, 1, -12, 1, (15, 8, 0)))
        self.assertEqual(cw62.recovery(trace(tag='1 0 12 1'))[3:6], (0, 12, 1))
        for q, alt, info in ((.29, 1, '1 1 0 0'), (.33, 1, '0 0 0 0'), (.29, 0, '0 0 0 0')):
            self.assertEqual(cw62.recovery(trace(q, alt, final=8, tag=info))[5], 0)

    def test_invalid(self):
        broken = trace()
        broken[5] = '0 .29 1 0 15 8 1'
        for lines in (broken, trace(.33), trace(alt=0), trace(tag='1 1 0 1'),
                      trace(tag='1 1 0 0'), trace(tag='1 1 12 0'), trace(.32),
                      trace(first=1 << 40), trace(tag='0 0 12 1')):
            with self.assertRaises(ValueError):
                cw62.recovery(lines)

    def test_missing(self):
        self.assertIsNone(cw62.recovery(['']*4+['observer 0', 'recovery62 0 0 0 0 0 -1 -1 -1']))
        self.assertIsNone(cw62.recovery(trace(.21, first=-1, second=-1, final=-1, tag='0 0 0 0')))

    def test_equal_weight(self):
        self.assertEqual(cw62.change((0, 3, 5), 0),
                         dict(errors=(0, 2, 2), fixed=1, added=1, retained=1))

    def test_exposure(self):
        def pair():
            return [[trace(), []], [trace(), []]]
        saved = {(1, 'clean'): None}
        for m, match in (('dual', 0), ('dip', 1)):
            t = cw62.observation(pair(), 1, m, bytes(14), saved)
            self.assertEqual((t['changed'], t['matched']), (1, match))
        with self.assertRaises(ValueError):
            cw62.observation([[trace(), []], [trace(final=1), []]], 1, 'dual', bytes(14), saved)

    def test_signal_only(self):
        w = dict(dual=[1.25]*31232, null=[.25]*31232)
        for depth in (.3, .2):
            w['dip'] = [1.25 + (10**(-depth)-1)*max(0., min(1., (i-13952)/96., (19071-i)/96.))
                        for i in range(31232)]
            if depth == .3:
                cw62.samples(w, 'dip')
                w['dip'][19072] -= .01
            with self.assertRaises(ValueError):
                cw62.samples(w, 'dip')
