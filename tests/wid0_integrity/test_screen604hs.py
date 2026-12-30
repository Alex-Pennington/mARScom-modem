# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from screen604hs import parse,summarize
from contextlib import redirect_stdout
import io


class Screen(TestCase):
    def pair(self,a,b):
        return '0'*40+'\n0 1 1 1 160 5 2 3 4 '+a+'\n1 1 1 1 160 5 3 4 5 '+b+'\n'

    def test_accounting(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(summarize([(0,self.pair('f'*40,'0'*40),'')]),[0,1])

    def test_reject_increased_errors(self):
        with self.assertRaises(AssertionError):
            summarize([(0,self.pair('0'*40,'f'*40),'')])

    def test_lost_endpoint(self):
        with self.assertRaises(ValueError):
            parse(self.pair('0'*40,'0'*40).replace('160','161'))
