# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from block604ca import measure, pack


class BlockTest(unittest.TestCase):
    def test_correct_endpoint_damaged_word(self):
        truth = '000000000000'
        payload = '800000000000'
        bits = int(pack(payload, 0))
        log = [f'Wordby 0 0 0 {bits} {bits}']
        native = (1, 1, 1, 48, 2, payload)
        self.assertEqual(measure(truth, 0, native, log)[1],
                         (2, 1, 48, 48, 1, [0, 1, 1], False))

    def test_prefix_and_length(self):
        truth = '000000000000'
        log = ['Wordby 1 0 0 0 0']
        for end, pos, payload, expected in [(0, -1, truth[:10], False),
                                            (1, 40, truth, False),
                                            (1, 48, truth, True)]:
            native = (1, 1, end, pos, 2, payload)
            self.assertEqual(measure(truth, 1, native, log)[1][-1], expected)
