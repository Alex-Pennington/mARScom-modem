# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from contextlib import redirect_stdout
from io import StringIO

from stage604cc import trace, word
from reach604cc import changes


class StageTest(unittest.TestCase):
    def test_partial_ignores_marker(self):
        t = 'f00000'
        expected, valid = word(t, 0)
        rest = ((1 << 40) - 1) ^ valid
        other = expected ^ rest
        lines = ['Blockby 0 0 0 0 0.50 0 0 1',
                 f'Wordby 0 0 {other} {other} {other}']
        with redirect_stdout(StringIO()):
            self.assertEqual(trace(t, (1, 1, 1, 24, 1, t), 0, lines), 0)

    def test_pending_then_release(self):
        t = '0'*20
        lines = ['Blockby 1 0 0 0 0.20 0 1 0', 'Wordby 1 0 0 0 0',
                 'Blockby 1 1280 0 1 0.40 0 0 1', 'Wordby 1 0 0 0 0']
        with redirect_stdout(StringIO()):
            self.assertEqual(trace(t, (1, 1, 0, -1, 2, t), 1, lines), 0)
            lines[-1] = 'Wordby 1 0 0 0 1'
            with self.assertRaises(AssertionError):
                trace(t, (1, 1, 0, -1, 2, t), 1, lines)

    def test_stopped_word_does_not_count(self):
        lines = ['Blockby 0 0 0 0 0.20 0 1 0']
        with redirect_stdout(StringIO()):
            self.assertEqual(trace('f'*10, (1, 1, 0, -1, 0, ''), 0, lines), 0)
        self.assertEqual(changes(0, 7, 12), [2, 1, 1])
