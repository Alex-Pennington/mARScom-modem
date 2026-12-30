# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from finger604az import np,masks,additions,union


class Masks(TestCase):
    def test_singleton(self):
        used = np.zeros((40,15),bool)
        used[:,7] = True
        self.assertEqual(list(masks(used)),[])
        added = list(additions(used))
        self.assertEqual(len({m.tobytes() for m in added}),14)
        self.assertTrue(all(m[:,7].all() and m.sum()==80 for m in added))
        self.assertEqual(used.sum(),40)

    def test_union(self):
        used = np.eye(3,dtype=bool)
        self.assertEqual(list(additions(used)),[])
        rows = list(masks(used))
        self.assertEqual(len(rows),3)
        for m in rows:
            self.assertTrue(np.all(m<=union(used)) and np.all(m.sum(1)==2))
