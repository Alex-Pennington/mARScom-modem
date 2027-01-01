# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from cw42_stop import prefix_changes, wid1_stop


class AdverseReceipt(unittest.TestCase):
    def test_rescored_prefix(self):
        truth = '00'*15
        arm = '0 0 1 1925 1 0 1 7 17 1 0 -1 2 3 1 8837 nine-fixed ' + truth[:20]
        stable = '0 0.5 1 0 0 0 0'
        lines = [truth, arm, arm, 'prefix 0'] + ['']*4 + [
            stable, '0 0.3 1 0 1048575 0 0', '0 0.1 0 1 0 0 0']
        self.assertEqual(prefix_changes(lines), [0, 20])
        for bad in (stable, '1 0.3 1 0 1048575 0 0', '0 0.3 1 0 1048575 1 0'):
            lines[9] = bad
            with self.assertRaises(ValueError):
                prefix_changes(lines)

    def test_shared_control_stop(self):
        arm = '0 0 1 4229 1 1 1 7 83 1 0 -1 0 3 1 8837 nine-fixed -'
        rows = ['00 0 0', arm, arm, 'prefix 0'] + ['']*4
        records = ['activity 0 0 0 0 0', 'scan 1']
        self.assertEqual(wid1_stop(rows, records), (4229, 8837.))
        for i, value in ((2, arm+'0'), (3, 'prefix 1'), (0, '00 1 0')):
            with self.assertRaises(ValueError):
                wid1_stop(rows[:i]+[value]+rows[i+1:], records)
        with self.assertRaises(ValueError):
            wid1_stop(rows, ['activity 7 1 1 1 1', 'scan 1'])
