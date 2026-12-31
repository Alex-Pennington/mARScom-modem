# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from unittest.mock import patch

import ceiling604kq as s


class Transfer(TestCase):
    def test_drop_only_failed_margin(self):
        a, b = (1, 2), (1, 3)
        rows = [(a, 'excluded', [1]), (b, 'excluded', [2])]
        with patch.object(s.b, 'reduce_proof', side_effect=[s.k.c.NonpositiveMargin(), [b]]) as fn:
            fresh, stale = s.transfer(None, 4, rows, [(2, 3)])
            self.assertEqual(fn.call_args.kwargs['endpoints'], s.p.ends)
        self.assertEqual(fresh, [b, (2, 3)])
        self.assertEqual(stale, [a])

    def test_malformed_is_fatal(self):
        with self.assertRaises(ValueError):
            s.transfer(None, 4, [((0, 1), 'excluded', [])], [])
        with self.assertRaises(ValueError):
            s.transfer(None, 4, [((0, 1), 'open', [])], [])

    def test_unexcluded_ten(self):
        paths = tuple(range(10))
        with self.assertRaisesRegex(ValueError, 'ceiling'):
            s.verify(paths, [paths[:9]], [])

    def test_new_nine_even_without_ten(self):
        paths = tuple(range(10))
        with self.assertRaisesRegex(ValueError, 'maximum'):
            s.verify(paths, [paths[:9]], [(0, 9)])
        self.assertEqual(s.verify(paths, [paths[:9], paths[1:]], [(0, 9)]), {8: 17, 9: 2})
