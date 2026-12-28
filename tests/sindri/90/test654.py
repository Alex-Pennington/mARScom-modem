"""Public, offline regression checks. No transmitter, decoder, controller or private data."""
from pathlib import Path
from hashlib import sha256
import copy
import json
import sys
import tempfile
import unittest

import survey654 as s


def event(payload, ok, eom, **tags):
    return dict(hex=payload.hex(), ok=ok, eom=eom, **tags)


def flags(row, data, family='A', label='none-mid'):
    return set(s.observe(dict(pcm='test', stop=4, frames=8, **row),
                         data, label, 'stream', family)['flags'])


class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.work.cleanup)
        cls.root = Path(cls.work.name)
        cls.index = dict(request=s.REQUEST, bundle=s.BUNDLE,
                         manifest=s.PINS['job.yaml'], accepted=[])
        cases = s.parse((JOB / 'qualify/cases.json').read_bytes())
        for c in cases:
            if c['expect'] != 'accept':
                continue
            raw = (JOB / 'qualify' / c['name'] / 'result.json').read_bytes()
            d = cls.root / c['task']
            d.mkdir(parents=True)
            (d / 'result.json').write_bytes(raw)
            cls.index['accepted'].append(dict(task=c['task'], exit=c['exit'],
                                              sha256=sha256(raw).hexdigest()))
        (cls.root / 'index.json').write_text(json.dumps(cls.index))
        cls.r = s.audit(JOB, cls.root)

    def test_coverage(self):
        self.assertTrue(self.r['smoke_verified'])
        self.assertEqual(892, len(self.r['missing']))
        self.assertEqual(3, len(self.r['details']))
        ordinary = [c for c in self.r['cells'] if c['panel'] == 'ordinary']
        self.assertEqual(99, len({c['mode'] for c in ordinary}))
        self.assertEqual(297, len(ordinary))
        self.assertEqual(891, sum(c['planned'] for c in ordinary))
        self.assertEqual(4, sum(c['planned'] for c in self.r['cells'] if c not in ordinary))
        self.assertTrue(all(not c['paths'] for c in self.r['cells'] if c['verified'] == 0))

    def test_identity(self):
        jobs = {x['task'] for x in self.index['accepted']}
        for key in ('manifest', 'request', 'bundle'):
            with self.assertRaises(ValueError):
                list(s.index_entries(dict(self.index, **{key: 'other'}), jobs))
        for change in ({}, {'task': 'unknown'}, {'exit': 1}):
            x = copy.deepcopy(self.index)
            item = x['accepted'][0]
            if change:
                item.update(change)
            else:
                x['accepted'].append(item)
            with self.assertRaises(ValueError):
                list(s.index_entries(x, jobs))
        with self.assertRaises(ValueError):
            s.parse('{"x":1,"x":2}')

    def test_wrong_hash(self):
        with tempfile.TemporaryDirectory() as folder:
            d = Path(folder)
            x = copy.deepcopy(self.index)
            key = x['accepted'][0]['task']
            (d / key).mkdir(parents=True)
            (d / key / 'result.json').write_bytes(b'{}')
            (d / 'index.json').write_text(json.dumps(x))
            with self.assertRaisesRegex(ValueError, 'digest mismatch'):
                s.audit(JOB, d)

    def test_rejections(self):
        with tempfile.TemporaryDirectory() as folder:
            d = Path(folder)
            jobs = s.pinned(JOB, d)
            for name in ('swapped', 'bad-pcm', 'empty-serial', 'silent-appc', 'silent-appd'):
                raw = (JOB / 'qualify' / name / 'result.json').read_bytes()
                key = s.parse(raw)['task']
                with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'verifier rejected'):
                    s.verified(d, key, jobs[key], raw)

    def test_serial(self):
        paths = self.r['details']['clean/1200S/0']['paths']
        a = paths['stream']
        self.assertIn('accepted_prefix_last_no_sequence', a['none-mid']['flags'])
        self.assertNotIn('nonexact_eom', a['none-mid']['flags'])
        self.assertIn('passing_last_no_sequence', a['none-late']['flags'])
        self.assertIn('accepted_exact', a['none-late']['flags'])
        self.assertIn('heuristic', a['legacy']['flags'])
        self.assertNotIn('explicit', a['legacy']['flags'])
        self.assertIn('explicit', a['short']['flags'])
        self.assertIn('nonexact_eom', a['step-full']['flags'])
        self.assertNotIn('wrong', a['step-full']['flags'])
        self.assertNotIn('last', paths['whole']['none-mid']['flags'])

    def test_appendices(self):
        for side in s.SIDES:
            c = self.r['details']['clean/C3200S/0']['paths'][side]
            d = self.r['details']['clean/D1S/0']['paths'][side]
            self.assertEqual(['rejected_empty'], c['none-mid']['flags'])
            self.assertIn('rejected_prefix', d['none-mid']['flags'])
            for arm, errors in [('none-late', 131), ('ramp-late', 220), ('dip-late', 0)]:
                self.assertEqual(errors, c[arm]['events'][0]['overlap_bit_errors'])
                self.assertFalse(c[arm]['events'][0]['clean'])
                self.assertIn('unclean_wrong' if errors else 'unclean_exact', c[arm]['flags'])

    def test_pairing(self):
        cell, = [c for c in self.r['cells'] if c['mode'] == 'C3200S' and c['condition'] == 'clean']
        a = cell['paths']['whole']
        self.assertNotIn('last', a['full']['outcomes'])
        self.assertEqual(1, a['ramp-late']['versus']['dip-late']['exact_to_wrong'])
        self.assertEqual(0, a['ramp-late']['versus']['none-late']['new_wrong'])
        self.assertEqual(1, a['dip-late']['versus']['none-late']['exact_gain'])
        self.assertEqual(1, a['ramp-late']['versus']['ramp-full']['exact_loss'])
        self.assertEqual({}, a['short']['versus'])

    def test_independent_events(self):
        x = b'ABCD'
        bad = bytes(v ^ 255 for v in x[:2])
        summary = s.classify(x, event(bad, True, True, sequence=1))
        self.assertEqual(summary['wrong_span'], [0, 1])
        self.assertEqual(summary['wrong_bytes'], 2)
        self.assertIsNone(s.classify(x, event(x[:2], True, False))['wrong_span'])
        row = dict(stream=[event(bad, True, True, sequence=1)],
                   blocks=[{'hex': bad.hex(), 'pass': '1', 'eom': '0', 'last': '0'},
                           {'hex': '', 'pass': '1', 'eom': '1', 'last': '1'}],
                   blocks_equal=True, early=1, fallback=1)
        f = flags(row, x)
        self.assertTrue({'accepted_complement', 'early_wrong_block', 'fallback',
                         'empty_passing_last', 'accepted_nonexact_explicit',
                         'short_cut_and_corrupt', 'short_cut_or_corrupt'} <= f)
        self.assertNotIn('accepted_prefix', f)
        row['early'] = 0
        self.assertNotIn('early_wrong_block', flags(row, x))
        row.update(stream=[event(x + b'0', True, False, sequence=0)], blocks=[])
        self.assertIn('accepted_extension', flags(row, x, label='legacy'))
        self.assertNotIn('accepted_corrupt', flags(row, x, label='legacy'))
        self.assertEqual({'no_event'}, flags(dict(stream=[]), x, 'C'))
        events = [event(v, True, True, clean=False) for v in (x, bad, bad)]
        f = flags(dict(stream=events), x, 'C')
        self.assertTrue({'mixed', 'wrong', 'accepted_exact', 'multiple_events'} <= f)

    def test_bounds(self):
        self.assertAlmostEqual(.63159685, s.interval(0, 3)['upper95_zero'])
        self.assertAlmostEqual(.56149703, s.interval(0, 3)['wilson95'][1])
        with self.assertRaises(ValueError):
            s.interval(0, 0)


if __name__ == '__main__':
    JOB = Path(sys.argv.pop(1))
    unittest.main()
