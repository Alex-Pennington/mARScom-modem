# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from train604fn import parse, distance


def fixture():
    lines=[]
    for arm in range(3):
        lines.extend([f'Rate {arm} 0 0 0','Block 0x1.2p-2 0 0',
                      f'D 0000000000 000000000{arm} 000000000{arm}', 'Gate 0 0'])
    return lines+['Cross 0 4 '+' '.join('000000000'+c for c in '01011222')]


class Shadow(TestCase):
    def test_full_cross(self):
        arms,x,rates=parse(fixture())
        self.assertEqual([len(arms),len(x),len(rates)],[3,1,3])
        self.assertEqual(x[0][0],4)
        self.assertEqual(distance(x[0][1][0],x[0][1][-1]),1)
        with self.assertRaises(AssertionError):
            distance('12','012')

    def test_both_self_controls(self):
        for index in (0,7):
            lines=fixture()
            tokens=lines[-1].split()
            tokens[3+index]='0000000003'
            lines[-1]=' '.join(tokens)
            with self.assertRaises(AssertionError):
                parse(lines)

    def test_incomplete_or_duplicate(self):
        lines=fixture()
        for bad in [lines[:-1],lines+lines[-1:],lines[:-1]+[lines[-1].rsplit(' ',1)[0]]]:
            with self.assertRaises(AssertionError):
                parse(bad)
