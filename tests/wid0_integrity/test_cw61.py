# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import cw60_logic
import cw61
import cw61_audit


class WordTwo(unittest.TestCase):
    def test_pairs(self):
        rows = list(cw61.roster())
        self.assertEqual(len(rows), 40)
        self.assertEqual({n for n, _, _ in rows}, {26143004, 26143005, 26143104, 26143105})
        self.assertEqual(len({(n, m) for n, m, _ in rows}), 40)
        for n, m, first in rows:
            self.assertIn((n ^ 1, m, first ^ 1), rows)
        self.assertEqual([f for _, _, f in rows[:20]], [1-f for _, _, f in rows[20:]])

    def test_contiguity(self):
        with TemporaryDirectory() as d:
            p = Path(d)
            self.assertEqual(cw61.archive(p), 0)
            (p/'26143005-clean').mkdir()
            with self.assertRaises(ValueError):
                cw61.archive(p)
            (p/'26143004-clean').mkdir()
            self.assertEqual(cw61.archive(p), 2)
            (p/'26143005-unknown').mkdir()
            with self.assertRaises(ValueError):
                cw61.archive(p)

    def test_scope(self):
        words = [0.0]*31232
        pulse = words.copy()
        for j in range(13952, 19072):
            pulse[j] = cw61.basis(j)
        w = {'null': words, 'nullcw': pulse}
        cw61.samples(w, 'nullcw')
        for i in (13951, 13952, 13964, 16423, 19071, 19072, 24191):
            with self.subTest(sample=i):
                pulse[i] += .01
                with self.assertRaises(ValueError):
                    cw61.samples(w, 'nullcw')
                pulse[i] = cw61.basis(i) if 13952 <= i < 19072 else 0.
        w['nullcw'] = words
        with self.assertRaises(ValueError):
            cw61.samples(w, 'nullcw')

    def test_matched_cut(self):
        base = [1.]*31232
        pulse = [0.]*31232
        pulse[16000] = .25
        mix = [a+b for a, b in zip(base, pulse)]
        w = dict(null=[0.]*31232, nullcw=pulse, dip=base, combined=mix, partial=mix[:26752])
        for m in ('partial', 'combined'):
            cw61.samples(w, m)
            w[m][16000] += .05
            with self.assertRaises(ValueError):
                cw61.samples(w, m)
            w[m][16000] -= .05
        w['partial'][100] = 2.
        with self.assertRaises(ValueError):
            cw61.samples(w, 'combined')

    def test_competing_word_and_final(self):
        for size in (14, 15):
            for competing in (True, False):
                a = cw60_logic.example(size, 6, competing, 0)
                # Prefix shape of the native trace plus a separate local trace.
                lines = a[:3]+[a[2]]+a[3:7]+['local 2']+a[3:7]
                self.assertEqual(cw61.competition(lines), competing)
                lines[5] = lines[5].rsplit(' ', 1)[0]+' 0'
                with self.assertRaises(ValueError):
                    cw61.competition(lines)

    def test_opposing_words_with_equal_weight(self):
        a = cw60_logic.example(14, 6, False, 0)
        lines = a[:3]+[a[2]]+a[3:7]+['local 2']
        fields = lines[5].split()
        fields[4:6] = ['3', '5']
        lines[5] = ' '.join(fields)
        self.assertTrue(cw61.competition(lines))

    def test_false_flag_is_counted_only_on_exact(self):
        for wrong in (False, True):
            a = cw60_logic.example(15, 0, True, 3)
            lines = a[:3]+[a[2]]+a[3:7]+['local 2']+a[7:]
            observations = [(40, 40, cw61.cw59.cw05.parse(a[2]))]*2
            with patch.object(cw61, 'paired_flag', return_value=True), \
                    patch.object(cw61.cw59, 'split', return_value=(0, 0, 0, ([2]*3+[0]*3, observations, []))):
                t = cw61.exposure([(lines, [])], 'third', bytes(15) if wrong else bytes(range(15)))
                for key in ('exposed', 'aligned_exposed', 'false_flags'):
                    self.assertEqual(t[key], int(not wrong))


class Recount(unittest.TestCase):
    @staticmethod
    def receipt(size, competing, mask):
        data = cw60_logic.example(size, 2, competing, mask)
        return data[:3]+[data[2], 'local 2', '-', '-']+data[3:]

    def test_independent_exposure(self):
        for size in (14, 15):
            for competing in (True, False):
                for mask in range(4):
                    rows = self.receipt(size, competing, mask)
                    counts, stage = cw61_audit.observe(rows, bytes(range(size)), 'EEEE')
                    self.assertEqual(counts['exposed'], int(competing))
                    self.assertEqual(counts['false_flag'], int(mask == 3))
                    self.assertEqual(stage['shared'], (int(mask == 3),)*3)
                    self.assertEqual(stage['native'], (int(competing), 0, 0))

    def test_end_only_is_insufficient(self):
        lines = self.receipt(15, True, 0)
        j = next(i for i, line in enumerate(lines) if line.startswith('observer '))
        lines[j] = lines[j].replace('5696', '5695', 1)
        t, _ = cw61_audit.observe(lines, bytes(range(15)), 'EEEE')
        self.assertEqual((t['exposed'], t['aligned'], t['flag']), (1, 0, 0))
        f = lines[j+1].split()
        f[10] = '0'
        lines[j+1] = ' '.join(f)
        t, _ = cw61_audit.observe(lines, bytes(range(15)), 'EEEE')
        self.assertEqual((t['exposed'], t['complete'], t['flag']), (0, 0, 0))

    def test_recovery_boundary(self):
        for q, alt, weak, expected in [(.28, 1, 0, True), (.31, 0, 0, False),
                                      (.33, 1, 0, False), (.24, 1, 1, False)]:
            row = f'0 {q} {alt} {weak} 9 1 1'
            self.assertEqual(cw61_audit.recovery_scope([row, row]), (q, expected))
        for q in ('.25', '.32', 'nan', '.22'):
            with self.assertRaises(ValueError):
                cw61_audit.recovery_scope([f'0 {q} 1 0 9 1 1']*2)

    def test_stale_trace(self):
        lines = self.receipt(14, True, 0)
        lines[8] = lines[8].rsplit(' ', 1)[0]+' 999'
        with self.assertRaises(ValueError):
            cw61_audit.observe(lines, bytes(range(14)), 'EEEE')


if __name__ == '__main__':
    unittest.main()
