# SPDX-License-Identifier: GPL-3.0-or-later
import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import weak610 as w


class TestWeak(unittest.TestCase):
    def test_frozen_arguments(self):
        self.assertEqual(list(w.cases()), [[s+100, m, o] for s, m, o in w.pulse610.cases()])
        with patch('weak610.subprocess.run', side_effect=TimeoutError) as run:
            with self.assertRaises(TimeoutError):
                w.collect('probe', next(w.cases()), Path('out'))
        self.assertEqual(run.call_args.args[0],
                         'probe 26124000 short -3 75 20 2 0 300 2700 pulse 01 2 write out/wave'.split())

    def test_same_seed_and_pairing(self):
        with TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            p = Path(d)
            for i, (s, mode, order) in enumerate(w.cases()):
                t = '00' * (15-s%2)
                a = [1, 1, 1, 4*len(t), 4, 0, 0, 0, 10, 11, 0, 0, 25]
                got = t
                if mode == 'null':
                    a[:5] = [1, 0, 0, -1, 0]
                    got = ''
                old = '01'+t[2:] if i in (0, 1) else got
                new = old if i == 1 else got
                r = [[s, mode, order], f'{i:064x}', t,
                     [[a, old, [0]], [a, new, [int(mode == 'pulse')]]]]
                (p/f'{i:02d}.json').write_text(json.dumps(r))
            self.assertIn('no repair with', w.decision(*w.report(p)))
            f = p/'01.json'
            r = json.loads(f.read_text())
            for arm in r[3]:
                arm[1] = r[2]
            f.write_text(json.dumps(r))
            self.assertEqual(w.decision(*w.report(p)), 'preliminary pass')
            r[2] = '02'+r[2][2:]
            f.write_text(json.dumps(r))
            with self.assertRaisesRegex(ValueError, 'unpaired'):
                w.report(p)
