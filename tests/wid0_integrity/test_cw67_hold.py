# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from unittest.mock import patch

import cw67_hold as hold


class Shadow(unittest.TestCase):
    def test_transfer_independent(self):
        rows = list(hold.roster())
        self.assertEqual(len(rows), len(set(rows)))
        self.assertEqual(len(rows), 40)
        self.assertEqual({n for n, _, _ in rows}, {26144704, 26144705, 26144804, 26144805})
        self.assertEqual([n for n, m, _ in rows if m == 'combined'],
                         [26144705, 26144704, 26144805, 26144804])
        for n, m, arm in rows:
            self.assertIn((n ^ 1, m, 1-arm), rows)

    def test_preserve_held_and_recovered(self):
        for state in ('WMMM', 'MMEE', 'WWWW', 'EEEE'):
            self.assertEqual(hold.transition(state, False), state[-1]*2)
        self.assertEqual(hold.transition('WWWW', True), 'WM')
        self.assertEqual(hold.transition('EEEE', True), 'EM')
        with self.assertRaises(ValueError):
            hold.transition('WMMM', True)

    def test_no_action_on_retry_or_missing(self):
        for native, guarded in (('a', 'b'), ('0 '*10+'0', '0 '*10+'0')):
            with (patch.object(hold.cw49, 'final', return_value=guarded),
                  patch.object(hold.cw67, 'proposal') as proposal):
                self.assertEqual(hold.decide((['', '', native], []), None, None, None),
                                 (False, None))
                proposal.assert_not_called()
