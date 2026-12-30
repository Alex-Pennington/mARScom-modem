# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from third604gl import check,np,h,cover
from force604gk import signs


class ThirdPosition(TestCase):
    def test_each_wire_position(self):
        rng=np.random.default_rng(604)
        soft=rng.normal(size=(40,2))
        for i in range(40):
            w=f'{1<<i:010x}'
            self.assertAlmostEqual(check(w,soft),float((soft*signs(h.labels(w))).sum()))

    def test_compact_witnesses(self):
        groups={'a':{1,2,4,5},'b':{1,2,3},'c':{4,5,6}}
        self.assertEqual(list(cover(groups,set(range(1,7)))),[('b',[1,2,3]),('c',[4,5,6])])
        with self.assertRaises(ValueError):
            list(cover(groups,{7}))
        self.assertEqual(list(cover({},set())),[])
