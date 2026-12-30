# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from challenge604av import judge


class Decision(TestCase):
    def test_partial_is_still_wrong(self):
        self.assertEqual(judge(7,1,0),'damage')
        self.assertEqual(judge(7,0,0),'repair')
        self.assertEqual(judge(0,1,0),'loss')
        for w in (0,1):
            self.assertEqual(judge(w,w,0),'keep')
