# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from fields604fh import group


class Fields(TestCase):
    def test_entry_layout(self):
        self.assertEqual([group(j) for j in range(49)], [2,1,2,2]+[4,4,8]*15)

    def test_reciprocal_mixtures(self):
        for k in (0,4,8,12,7,11,15):
            self.assertEqual([bool(group(j)&k) for j in range(49)],
                             [not group(j)&(15^k) for j in range(49)])
