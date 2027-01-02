# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import cw05
import cw59
import cw59_audit


def example(size):
    msg = bytes(range(size))
    x = cw05.parse(f'0 0 1 0 1 0 1 7 17 1 1 {size*8} 4 1 1 8832 single-fixed {msg.hex()}')
    new = msg[:5]+b'abcde'+msg[10:]
    view = x._replace(got=new)
    padded = (new+cw59.audit.MARKER).ljust(20, b'\0')
    stages = []
    for arm in (1, 2):
        for j in range(0, 20, 5):
            value = int.from_bytes(padded[j:j+5], 'big')
            stages.append(f'{arm} .55 1 0 {value} {value} {value}')
    return x, [64, 64, 64, 0, 0, 0], [view, view], stages


class SecondWord(unittest.TestCase):
    def test_clean_scan_is_not_a_decode(self):
        x, times, _, _ = example(15)
        idle = x._replace(attempt=0, eom=0, blocks=0, end=-1, got=b'')
        arms = [(2, 40, idle), (1, 20, idle)]
        cw59.control('clean', (times, arms, []))
        for m in ('other', 'null', 'nullcw', 'cut', 'partial'):
            with self.assertRaises(ValueError):
                cw59.control(m, (times, arms, []))
        with self.assertRaises(ValueError):
            cw59.control('clean', (times, [(40, 40, x), arms[1]], []))
        with self.assertRaises(ValueError):
            cw59.control('clean', (times, arms, ['unexpected stage']))
        fields = cw59.first_pin('binary receiver driver observer').split()
        self.assertEqual(fields[:2]+fields[-1:], ['binary', 'receiver', 'observer'])
        self.assertNotEqual(fields[2], 'driver')

    def test_scope_and_pairs(self):
        rows = list(cw59.roster())
        self.assertEqual(len(rows), 40)
        self.assertEqual(len({(n, m) for n, m, first in rows}), 40)
        self.assertEqual(sum(row[2] for row in rows), 20)
        for n, m, first in rows:
            self.assertNotIn(n, range(27400000, 27510000))
            self.assertIn((n ^ 1, m, first ^ 1), rows)

    def test_flags(self):
        for size in (14, 15):
            x, times, views, stages = example(size)
            self.assertTrue(cw59.flag(x, times, views, stages))
            self.assertFalse(cw59.flag(views[0], times, views, stages))
            for idx in range(len(times)):
                bad = times[:]
                bad[idx] += 1
                self.assertFalse(cw59.flag(x, bad, views, stages))
            for arm, v in enumerate(views):
                for change in [dict(eom=0), dict(attempt=0), dict(raw=83), dict(blocks=3),
                               dict(end=x.end-1), dict(got=x.got)]:
                    bad = views[:]
                    bad[arm] = v._replace(**change)
                    self.assertFalse(cw59.flag(x, times, bad, stages))
            for i in list(range(5))+list(range(10, size)):
                data = bytearray(x.got)
                data[i] ^= 1
                self.assertFalse(cw59.flag(x._replace(got=bytes(data)), times, views, stages))

    def test_all_passes_required(self):
        for size in (14, 15):
            x, times, views, stages = example(size)
            for i, row in enumerate(stages):
                self.assertFalse(cw59.flag(x, times, views, stages[:i]+stages[i+1:]))
                for k in (4, 5, 6):
                    changed = stages[:]
                    fields = row.split()
                    fields[k] = str(int(fields[k]) ^ 1)
                    changed[i] = ' '.join(fields)
                    self.assertFalse(cw59.flag(x, times, views, changed))

    def test_posthoc_masks(self):
        for size in (14, 15):
            _, _, views, rows = example(size)
            msg = views[0].got
            zero = [(0, 0, 0)]*4
            self.assertEqual(cw59_audit.masks(rows, 1, msg), zero)
            for j in (2, 3):
                for k in (4, 5, 6):
                    bad = rows[:]
                    fields = bad[j].split()
                    fields[k] = str(int(fields[k]) ^ 5)
                    bad[j] = ' '.join(fields)
                    actual = cw59_audit.masks(bad, 1, msg)
                    self.assertEqual(actual[j][k-4], 5)
                    self.assertEqual(sum(map(sum, cw59_audit.errors(actual))), 2)
                    self.assertEqual(cw59_audit.masks(bad, 2, msg), zero)
            for bad in [rows[1:], rows + rows[:1], ['1 .5 1 0 -1 0 0'] + rows[1:],
                        ['1 .5 1 0 0 0 1099511627776'] + rows[1:]]:
                with self.assertRaises(ValueError):
                    cw59_audit.masks(bad, 1, msg)

    def test_wave_contrasts(self):
        n = 31232
        noise = [0.1]*n
        pulse = [0.3 if 13952 <= i < 24192 else 0. for i in range(n)]
        atten = [(10**(-.2)-1)*max(0., min(1., (i-13952)/96., (19071-i)/96.))
                 for i in range(n)]
        w = dict(null=noise, nullcw=[.1+s for s in pulse], dual=[1.1]*n,
                 dip=[1.1+d for d in atten], third=[1.1+s for s in pulse],
                 combined=[1.1+s+d for s, d in zip(pulse, atten)])
        w['partial'] = w['combined'][:26752]
        for label in w:
            cw59.samples(w, label)
        for label, i in [('dip', 14000), ('dip', 19200), ('third', 18104), ('combined', 14900),
                         ('partial', 24191), ('combined', 13000), ('nullcw', 26000)]:
            w[label][i] += .01
            with self.assertRaises(ValueError):
                cw59.samples(w, label)
            w[label][i] -= .01


if __name__ == '__main__':
    unittest.main()
