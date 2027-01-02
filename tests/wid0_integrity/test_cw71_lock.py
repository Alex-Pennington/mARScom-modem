# SPDX-License-Identifier: GPL-3.0-or-later
from array import array
import unittest

import cw36
import cw71
import cw71_audit as audit
import cw71_lock as lock


class Lock(unittest.TestCase):
    def test_audit_prefix(self):
        rows = list(cw71.roster())
        names = [f'{n}-{cell}' for n, cell, _ in rows]
        for i in range(1, len(rows)+1):
            self.assertEqual(audit.ordered(set(names[:i])), rows[:i])
        with self.assertRaises(ValueError):
            audit.ordered(set(names[1:]))

    def test_independent_read(self):
        for token, arm in [('1/0/50/1/1/1/.24/0', 1), ('1/0/51/0/0/1/-1/0', 0),
                           ('1/0/-1/0/0/0/-1/1', 0), ('9/0/50/1/0/1/-1/162/33/0', 0)]:
            x = cw36.trace(token, arm)
            r = audit.read(token, arm)
            self.assertEqual((r[5], r[6], r[7], r[8]), (x[3], x[6] >= 0, x[6], x[4]))
        with self.assertRaises(ValueError):
            audit.read('1/0/50/1/0/1/.24/0', 1)

    def test_distant_window(self):
        self.assertFalse(set(lock.DRAWS) & set(cw71.DRAWS))
        self.assertEqual(len(set(lock.CELLS)), 13)
        self.assertEqual(lock.position('far', 1000), 5256)
        self.assertEqual(lock.position('near_inv', 1000), 1160)
        self.assertEqual(lock.position('far_inv', 29000), 25064)
        self.assertEqual(lock.position('lsingle', 29000), 2112)
        with self.assertRaises(ValueError):
            lock.position('near', 31000)

    def test_distinguish_lock_and_count(self):
        r = (1, [(1, [12])])
        s = (1, [(1, [13])])
        obs = dict(plain=r, near=s, far=r)
        self.assertEqual(lock.timing(obs, ''), 'count changed')
        obs['near'] = (6, s[1])
        self.assertEqual(lock.timing(obs, ''), 'lock moved')
        obs['near'] = r
        obs['far'] = s
        self.assertEqual(lock.timing(obs, ''), 'far changed')
        obs['far'] = r
        self.assertEqual(lock.timing(obs, ''), 'unchanged')
        obs['near'] = (1, [])
        self.assertEqual(lock.timing(obs, ''), 'missing or changed roster')

    def test_inversion(self):
        w = {'plain': array('d', [0.])*31232}
        with self.assertRaises(ValueError):
            lock.wave(w, 'near_inv', 1160, w['plain'][:])
