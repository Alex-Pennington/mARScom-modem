# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import rival604kj as j


class Coverage(TestCase):
    def setUp(self):
        self.found = {i: list(range(n)) for i, n in zip(j.WATCH, j.COUNTS, strict=True)}
        self.reserve = {j.SPARE: list(range(235))}
        self.rows = [((a, i, v), 'witness' if (i, v) == (748, 5) else 'excluded', ())
                     for a in j.NINES for i in j.WATCH for v in self.found[i]]

    def test_both_regions(self):
        keys = j.obligations(self.found, self.rows, self.reserve)
        self.assertEqual(set(keys), {(a, 748, 5, j.SPARE, w)
                                     for a in j.NINES for w in range(235)})

    def test_no_credit_for_unchecked_spare(self):
        for rivals in [[], list(range(234)), [1]*235]:
            with self.assertRaises(ValueError):
                j.obligations(self.found, self.rows, {j.SPARE: rivals})

    def test_missing_or_new_loss(self):
        for tag in ['witness', 'open']:
            rows = self.rows[1:] + [(self.rows[0][0], tag, ())]
            with self.assertRaises(ValueError):
                j.obligations(self.found, rows, self.reserve)
        with self.assertRaises(ValueError):
            j.obligations(self.found, self.rows[1:], self.reserve)

    def test_pair_and_control(self):
        def checks(keys):
            return [(key, 'excluded', ()) for key in keys]

        args = self.found, self.rows, self.reserve
        with self.assertRaises(ValueError):
            j.audit(*args, lambda keys: checks(keys[:-1]), None)
        for lost in [(), (748, j.SPARE), (366,)]:
            with self.assertRaises(ValueError):
                j.audit(*args, checks, lambda a, z: (9, 10, 11, lost))
