# SPDX-License-Identifier: GPL-3.0-or-later
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

import cw64
from cw64_frame import MARKER, grade, scan, trace


def words(data):
    return tuple(int.from_bytes(data[i:i+5], 'big') for i in range(0, len(data), 5))


def native(msg):
    return ['reads 0', '-', '0 0 1 0 1 0 1 7 17 1 1 %s 4 3 1 8834.1 - %s' %
            (len(msg)*8, msg.hex()), '-', '0 0.96 1 0 1 1 1', 'observer 0',
            'recovery62 1 0 0 0 0 0 0 '+str(int.from_bytes(msg[5:10], 'big'))]


class ShiftedStudy(unittest.TestCase):
    def test_split_and_cut(self):
        for length in [14, 15]:
            msg = b'W'*length
            w = words((msg+MARKER).ljust(20, b'\0'))
            self.assertEqual(scan(w), (8*length, msg, True))
            self.assertEqual(scan(w[:3]), (-1, None, False))
            self.assertEqual(scan((*w[:3], w[3] ^ 1)), (8*length, msg, False))

    def test_unaligned_and_first(self):
        self.assertEqual(scan([int.from_bytes(MARKER, 'big') << 5]), (3, None, True))
        self.assertEqual(scan(words(MARKER+b'\0'+MARKER+b'\0')), (0, b'', False))
        with self.assertRaises(ValueError):
            scan([1 << 40])

    def test_training_only(self):
        a = native(b'z'*14)
        self.assertEqual(trace(a), (8834, 1))
        a[2] = ' '.join(a[2].split()[:10]+['0', '-1', '2', '3', '1', '8834.1'])
        a[-1] = 'unavailable'
        self.assertEqual(trace(a), (8834, 1))
        a[2] = a[2].replace('0 1 7 17', '1 1 7 83')
        self.assertIsNone(trace(a))

    def test_bad_payload_with_correct_marker(self):
        msg = b'a'*15
        w = words(msg+MARKER+b'\0')
        damaged = (*w[:2], w[2]^1, w[3])
        t = grade((w, damaged, None), native(msg), msg, 'combined', None)
        self.assertEqual((t['adjusted_bad_end'], t['adjusted_lost'], t['adjusted_position']),
                         (1, 1, 1))
        self.assertEqual(grade((w, damaged, None), native(msg), msg, 'partial', None)['control_end'], 1)

    def test_shift_and_scope(self):
        i = np.arange(13952, 19072)
        z = np.zeros(31232)
        for hz, ok in ((1734, True), (1638, False)):
            y = z.copy()
            y[i] = np.minimum(1., np.minimum(i-13952, 19071-i)/96.)*np.cos(
                2.92+2*np.pi*(hz+120*i/31231)*i/9600)
            if ok:
                cw64.samples({'null': z, 'nullcw': y}, 'nullcw')
                y[i[0]-1] = .01
            with self.assertRaises(ValueError):
                cw64.samples({'null': z, 'nullcw': y}, 'nullcw')

    def test_decisions(self):
        e = Counter(inputs=16, accurate=16, swept_folds=16, bypass_folds=16)
        f = Counter(clean_checked=4, frames=16, four_words=16, adjusted_word=16, adjusted_exact=16)
        self.assertEqual(cw64.decision(e, f), 'inconclusive')
        f['conflict'] = 1
        self.assertEqual(cw64.decision(e, f), 'reject')
        f['correct_support'] = 1
        self.assertEqual(cw64.decision(e, f), 'supported offline only')
        for key in ('adjusted_lost', 'adjusted_bad_end', 'control_end', 'clean_bad',
                    'false_support', 'damaged_native'):
            self.assertEqual(cw64.decision(e, f+Counter({key: 1})), 'reject')
        self.assertEqual(cw64.decision(e+Counter(corrected_false_flips=1), f), 'reject')

    def test_no_replay(self):
        rows = list(cw64.roster())
        self.assertEqual(len(set(rows)), 40)
        self.assertFalse(set(cw64.SEEDS).intersection(cw64.cw63.SEEDS))
        with TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p/'26143605-clean').mkdir()
            with self.assertRaises(ValueError):
                cw64.archive(p)
            (p/'26143604-clean').mkdir()
            self.assertEqual(cw64.archive(p), 2)
