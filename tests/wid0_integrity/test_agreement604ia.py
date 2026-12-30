# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from agreement604ia import evaluate, unpack, pack


class Agreement(unittest.TestCase):
    def test_packing(self):
        for i in range(40):
            value = (1 << i).to_bytes(5, 'big')
            self.assertEqual(unpack(pack(value.hex(), 0)), value)
        with self.assertRaises(ValueError):
            unpack(1 << 40)

    def check_case(self, first, refined, final, truth='00', calls=1):
        out = pack(final + '4b65a5b2', 0)
        stock = [1, 1, 1, 8, 1, calls, 1, 0, final]
        return evaluate(truth, stock, [
            'Entered 0 400', f'Stage 0 400 .28 1 {first} {refined} 0 0 {out}'])

    def test_agreement(self):
        exact = pack('004b65a5b2', 0)
        self.assertEqual(self.check_case(exact, exact, '02')[1], 'corrected')
        bad = pack('024b65a5b2', 0)
        self.assertEqual(self.check_case(bad, bad, '00')[1], 'wrong')
        self.assertEqual(self.check_case(bad, bad ^ 4, '00')[1], 'unchanged')
        self.assertEqual(self.check_case(exact ^ 4, exact ^ 4, '00')[1], 'endpoint changed')

    def test_equal_counts_do_not_prove_equal_words(self):
        a, b = [pack(x+'4b65a5b2', 0) for x in ('01', '02')]
        rows, result = self.check_case(a, b, '00')
        self.assertEqual(rows, [(0, False, 1, 1, 0)])
        self.assertEqual(result, 'unchanged')
        with self.assertRaises(ValueError):
            self.check_case(a, b, '00', calls=2)
