# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
import position777 as p


class TestPosition(unittest.TestCase):
    log = """position 0 3432 3456 1 2934 .98 .99 .05
position 31 3432 3456 2 5517 .41 .45 .99
run 26124502 429 24277 2 0.12 9000
burst 2400 3432 1 1 1 0
burst 24277 512 1 1 0 1
"""

    def test_thresholds(self):
        self.assertTrue(p.continuation(.55, .55, .299))
        self.assertFalse(p.continuation(.55, .55, .30))
        self.assertFalse(p.continuation(.54, .55, 0))
        self.assertFalse(p.continuation(.55, .54, 0))
        for bad in (float('nan'), float('inf'), -1, 2):
            with self.assertRaises(ValueError):
                p.continuation(bad, .6, .2)

    def test_split(self):
        r = p.score(26124502, self.log)
        self.assertTrue(r['start_misplaced'] and r['start_veto'])
        self.assertFalse(r['end_misplaced'] or r['end_veto'])

    def test_reject_invalid(self):
        for orig, change in [('3456 2', '3456 1'), ('31 3432', '31 3431'), ('1 1 0 1', '1 1 0 0'),
                             ('26124502', '26124503'), ('24277 512', '24477 512'),
                             ('0.12', 'nan'), ('3432 1 1', '3432 0 1')]:
            with self.subTest(orig=orig), self.assertRaises(ValueError):
                p.score(26124502, self.log.replace(orig, change))
        with self.assertRaises(ValueError):
            p.score(26124502, self.log.split('burst')[0])
        with self.assertRaises(ValueError):
            p.summarize([p.score(26124502, self.log)]*10)

    def test_longer_twin(self):
        log = self.log.replace('26124502', '26124512').replace('24277', '34609')
        log = log.replace('run ', 'embedded 904 5453 8036\nrun ').replace('.41 .45 .99', '.99 .99 .07')
        self.assertTrue(p.score(26124512, log, True)['end_veto'])
        for bad in [log.replace('904', '903'), log.replace('8036', '5453'),
                    log.replace('embedded', 'absent')]:
            with self.assertRaises(ValueError):
                p.score(26124512, bad, True)
        with self.assertRaises(ValueError):
            p.score(26124512, log)

    def test_pairing_and_errors(self):
        rows = [dict(seed=s, embedded=t, join=200 if t else 100, cpu=.2, kib=100,
                     start_veto=True, end_veto=t, start_misplaced=False, end_misplaced=False)
                for s in p.PAIRS for t in (False, True)]
        result = p.summarize_pairs(rows)
        self.assertEqual((result['start_false'], result['end_false'], result['end_missed']), (10, 0, 0))
        rows[1]['end_veto'] = False
        self.assertEqual(p.summarize_pairs(rows)['end_missed'], 1)
        with self.assertRaises(ValueError):
            p.summarize_pairs(rows[:-1]+[rows[1]])
        rows[1]['join'] = 100
        with self.assertRaises(ValueError):
            p.summarize_pairs(rows)
