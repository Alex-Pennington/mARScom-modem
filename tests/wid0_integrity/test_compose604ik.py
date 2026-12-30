# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from compose604ik import effects, classify


class Compose(TestCase):
    def test_joint_loss_and_cancellation(self):
        changed = dict.fromkeys(range(40), False)
        failed = {(i, m): False for i in range(40) for m in (1, 2, 3)}
        changed[0] = True
        self.assertEqual(classify(changed, failed), (1, 0, 1, 0, 0, 0))
        k = effects()[0][0]
        failed[k] = True
        hit = sum(k in group for group in effects())
        self.assertEqual(classify(changed, failed), (1, hit, 0, hit-1, 0, 1))
        del failed[k]
        with self.assertRaises(ValueError):
            classify(changed, failed)
