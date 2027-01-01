# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic accounting tests only. No receiver execution or trial data."""
import unittest

import cw49_qualification as q


def artificial():
    for task, seed, series, i in q.roster():
        m = task.split('-')[0]
        n = 15 - seed % 2
        raw = 50 if m in q.HEADER[:3] else 83 if m in q.HEADER[3:] or m == 'other' else 17
        exact = dict(counts=[1, 1, int(raw == 83), 3 if raw == 50 else 1, 7, 1, 1, 8*n, 1],
                     raw=raw, size=n, payload='match')
        miss = dict(counts=[0, 0, -1, -1, 0, 0, 0, -1, 0], raw=-1, size=0, payload='')
        row = dict(task=task, seed=seed, mode=m, truth='match', gate='checked', rejected=0,
                   cpu_ns=2, trial_ns=3, peak_kib=65536)
        for a in q.ARMS:
            fail = (m.startswith('null') or m.endswith('cut') or m == 'partial' or
                    (m == 'third' and a in ('native', 'prior')))
            row[a] = (miss if fail else exact).copy()
        yield row, series, i


class Qualification(unittest.TestCase):
    def test_schedule(self):
        rows = list(q.roster())
        self.assertEqual(len(rows), 5505)
        self.assertEqual(len({x[0] for x in rows}), len(rows))
        self.assertEqual(sum(x[2] == 'header' for x in rows), 384)
        with self.assertRaises(ValueError):
            q.analyze([])
        with self.assertRaises(ValueError):
            q.analyze(list(artificial())[1:])

    def test_exact_inference(self):
        self.assertAlmostEqual(q.upper95(0, 256), 1-.05**(1/256))
        self.assertAlmostEqual(q.upper95(1, 2), .95**.5)
        self.assertEqual(q.upper95(2, 2), 1)
        self.assertEqual(q.sign([0]*8)['p'], 1)
        self.assertEqual(q.sign([1]*6 + [0]*4)['p'], .03125)

    def test_paired(self):
        result = q.analyze(artificial())
        self.assertEqual(result['decision'], 'panel_only')
        self.assertEqual(result['tests']['prior']['wins'], 256)
        self.assertEqual(result['stress_pairs']['prior']['ME'], 512)
        self.assertEqual(result['stress_pairs']['split']['EE'], 2048)
        self.assertEqual(len(result['block_cpu']), 20)

    def test_adverse(self):
        rows = list(artificial())
        rows[1][0]['trial']['payload'] = 'wrong'
        rows[2][0]['trial']['payload'] = 'wrong'
        rows[2][0].update(gate='hold', peak_kib=65537, trial_ns=4)
        for r, _, _ in rows:
            if r['mode'] in ('null', 'partial') and r['seed'] == 27400004:
                r['trial'] = rows[0][0]['trial']
            if r['mode'] == 'third':
                r['native'] = r['trial']
        result = q.analyze(rows)
        self.assertEqual(result['decision'], 'hold')
        self.assertEqual(result['channel_draws_with_wrong'], 1)
        self.assertEqual(result['reasons']['trial_wrong'], 2)
        self.assertNotIn('prior', result['tests'])
        for reason in ('peak_rss', 'block_cpu_or_coverage', 'guard_changed_signal',
                       'exact_loss', 'cut', 'unsafe_noise', 'scorer_hold', 'no_gain_vs_native'):
            self.assertGreater(result['reasons'][reason], 0)


if __name__ == '__main__':
    unittest.main()
