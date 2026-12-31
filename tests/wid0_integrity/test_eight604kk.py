# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

import eight604kk as e


class Reserve(TestCase):
    def setUp(self):
        self.a, self.b = (1, 2), (2, 3)
        self.groups = [self.a, self.b]
        self.targets = (4, 5)
        self.rivals = {4: [9, 10], 5: [11]}
        self.rows = [((a, i, v), 'witness' if a == self.a or i == 4 else 'excluded', ())
                     for a in self.groups for i in self.targets for v in self.rivals[i]]

    def start(self):
        return e.initial(self.groups, self.rivals, self.rows, self.targets)

    def test_concurrent(self):
        need, history = self.start()
        self.assertEqual(need, {self.a: 2, self.b: 1})

        def check(sets, i):
            self.assertEqual(sets, self.groups if i == 6 else [self.a])
            return {i: [12]}, [((a, i, 12), 'excluded', ()) for a in sets]

        left, stages = e.supplement(need, history, (6, 7, 8), check)
        self.assertFalse(left)
        self.assertEqual(stages, [(6, 2, 1, 1), (7, 1, 0, 0)])

    def test_no_repeated_credit(self):
        def check(sets, i):
            return {i: [12]}, [((a, i, 12), 'reused', ()) for a in sets]

        for spare in [(4,), (6, 6), (3,)]:
            with self.assertRaises(ValueError):
                e.supplement(*self.start(), spare, check)

    def test_incomplete_challenges(self):
        for rows in [self.rows[:-1], self.rows[1:]+self.rows[1:2]]:
            with self.assertRaises(ValueError):
                e.initial(self.groups, self.rivals, rows, self.targets)

    def test_unresolved_condition(self):
        self.rows[0] = self.rows[0][0], 'open', None
        with self.assertRaises(ValueError):
            self.start()

    def test_no_credit_on_relaxed_proposal(self):
        def check(sets, i):
            return {i: [12]}, [((a, i, 12), 'unprotected', None) for a in sets]

        need, history = self.start()
        self.assertEqual(e.supplement(need, history, (6,), check)[0], need)


class SimultaneousLoss(TestCase):
    def setUp(self):
        self.sets = [(i,) for i in range(16)]
        self.found = {748: list(range(6)), 1448: list(range(25))}
        self.risks = [(((15,), i, v), 'unprotected', None) for i, v in [(748, 5), (1448, 24)]]

    @staticmethod
    def joint(keys):
        return [(keys[0], 'witness', ())]

    def test_single_displacement_is_insufficient(self):
        args = self.sets, self.found, self.risks
        for lost in [(748,), (1448,), (1448, 819)]:
            with self.assertRaisesRegex(ValueError, 'ranking'):
                e.control(*args, self.joint, lambda a, z: (8, 10, 15, lost))

    def test_control_requires_both_threats(self):
        with self.assertRaisesRegex(ValueError, 'missing control'):
            e.control(self.sets, self.found, self.risks[:1], None, None)
        with self.assertRaisesRegex(ValueError, 'simultaneous'):
            e.control(self.sets, self.found, self.risks,
                      lambda keys: [(keys[0], 'open', None)], None)
