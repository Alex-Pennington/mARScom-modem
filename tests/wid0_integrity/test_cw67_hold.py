# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from unittest.mock import patch

import cw67_hold as hold
from cw67_audit import shadow
from cw67_shared import construct, neighbors
from cw60_logic import example
from cw60_audit import blind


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

    def test_shared_change(self):
        for size in (14, 15):
            initial = example(size, 0, False, 0)
            saved = initial.copy()
            original = bytes(range(size))
            options = neighbors(original)
            self.assertEqual(len(set(options)), 40)
            for changed in options:
                fields, _ = construct((initial, []), changed)
                self.assertTrue(blind(fields))
                self.assertEqual(fields[:8], saved[:8])
            self.assertEqual(initial, saved)
            for bad in (original, b'Z'+original[1:], bytes(size)):
                with self.assertRaises(ValueError):
                    construct((initial, []), bad)

    def test_conditional_receipt(self):
        # Fast path on an unchanged final row with full observer evidence.
        lines = example(14, 2, False, 3)
        lines.insert(3, lines[2])
        lines.append('recovery62')
        record = [['tag', 'hash'], True, [.1, .1], 4]
        self.assertEqual(shadow(lines, record, 'tag', 'hash'), (True, 4))
        for corrupt in ([['tag', 'wrong'], *record[1:]], [record[0], False, [.1, .1], 4],
                        [record[0], True, [float('nan'), .1], 4], [*record[:3], 0],
                        [record[0], True, [1e-12, .2], 4], [record[0], False, None, 1]):
            with self.assertRaises(ValueError):
                shadow(lines, corrupt, 'tag', 'hash')
