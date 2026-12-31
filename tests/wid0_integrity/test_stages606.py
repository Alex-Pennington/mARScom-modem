# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from stages606 import second, validate
from test_final605 import pair


class TestAttribution(unittest.TestCase):
    def setUp(self):
        self.row = pair(old='00'*5+'80'+'00'*9, votes=3)
        old, text, _ = self.row[3][0]
        self.out = self.row[2]+'\n0 '+' '.join(map(str, old))+' '+text
        self.err = 'word2 0.28 1 0 19 '+('1'*40)+' '+('0'*40)+' '+second(text)+'\n0 1 -1 1'

    def test_errors(self):
        self.assertEqual(validate(self.row, self.row[1], self.out, self.err),
                         ([0.28, 1, 0, 19], [40, 0, 1]))

    def test_drift(self):
        with self.assertRaisesRegex(ValueError, 'waveform'):
            validate(self.row, '0'*64, self.out, self.err)
        for changed in (self.out[:-2]+'10', self.out.replace(' 120 ', ' 112 '),
                        self.out.replace(' 4 ', ' 3 ')):
            with self.assertRaisesRegex(ValueError, 'stock'):
                validate(self.row, self.row[1], changed, self.err)
        with self.assertRaisesRegex(ValueError, 'trace'):
            validate(self.row, self.row[1], self.out, self.err.replace('1'+'0'*39, '0'*40))

    def test_word_boundaries(self):
        self.assertEqual(second('ff'*5+'00'*5+'ff'), '0'*40)
        with self.assertRaisesRegex(ValueError, 'short'):
            second('ff'*9)


if __name__ == '__main__':
    unittest.main()
