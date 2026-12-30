# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from early1097 import decisions,critical,np


class Early(unittest.TestCase):
    def test_threshold(self):
        self.assertEqual(critical(np.array([-30,-31,-29,60])),[0,1])

    def test_identical(self):
        self.assertEqual(decisions([1]*4680,[0]*1920),[set(),set()])
