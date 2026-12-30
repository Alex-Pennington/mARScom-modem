# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from stages604hy import match, inspect_word, released, inputs, CASES


class Stages(unittest.TestCase):
    out = '00\n0 1 1 1 8 1 1 2 3 00\n1 1 1 1 8 1 1 2 3 00\n'
    word = '004b65a5b2'
    line = 'Stage 0 .5 1 0 0 -1' + (' ' + word)*4 + '\n'

    def test_inputs(self):
        pairs = list(inputs(CASES))
        self.assertEqual(8, len(set(k for k, _ in pairs)))
        for (_, lo), (_, hi) in zip(pairs[::2], pairs[1::2]):
            self.assertEqual(lo[:2]+lo[3:], hi[:2]+hi[3:])
            self.assertEqual(hi[2], '8')

    def test_normalization(self):
        a = self.out, 'Joint 0 3 1 0 0.123456789012345 32', b'x'
        b = self.out.replace('1 2 3', '4 5 6'), 'Joint 0 3 1 0 0.123456789012', b'x'
        self.assertEqual(match(a, b), b[:2])
        for bad in [(b[0], b[1], b'y'), (b[0], b[1].replace('.12', '.13'), b'x'),
                    (b[0].replace('6 00', '6 01'), b[1], b'x')]:
            with self.assertRaises(ValueError):
                match(a, bad)

    def test_release(self):
        self.assertEqual(released(self.out, self.line)[0], b'\x00')
        for bad in [self.line*2, self.line.replace('b2', 'b3'), '']:
            with self.assertRaises(ValueError):
                released(self.out, bad)

    def test_signed_delay_and_radius(self):
        line = self.line.replace('.5 1 0 0 -1', '.28 1 0 0 -10')
        ranks = 'Rank 0 0000000007\n'*1536 + 'Rank 0 ' + self.word + '\n'
        self.assertEqual(inspect_word(line+ranks, 0, 0)['top8'], 3)
        with self.assertRaises(ValueError):
            inspect_word(line, 0, 0)

    def test_split_vote(self):
        line = 'Stage 0 .28 1 0 0 0 1 0 0 0\n'
        views = ''.join(f'View 0 {i} 0 {i%2} {i%2}\n' for i in range(1, 1537))
        log = line + views + 'Scores 0 2 2 2 1\nScores 0 1 1 1 2\nJoint 0 2 0 0 1\n'
        self.assertEqual(inspect_word(log, 0, 1)['ranks'], [1, 1, 1, 2])
        with self.assertRaises(ValueError):
            inspect_word(log.replace('Joint 0 2 0', 'Joint 0 2 1'), 0, 1)
