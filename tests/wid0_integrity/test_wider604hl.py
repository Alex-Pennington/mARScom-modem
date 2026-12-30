# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from wider604hl import TemporaryDirectory,Path,build,strict,path,h,signs,np,matrix,WEIGHTS


class TestWider(TestCase):
    def test_shifts_and_tie(self):
        w='abcde00123'
        v=signs(h.labels(w))
        q=np.random.default_rng(604).normal(size=v.shape)
        data=np.stack([v,-v,q,np.zeros_like(v),v*1e-6,-v*1e-6]).reshape(3,2,40,2)
        with TemporaryDirectory() as d:
            exe=Path(d)/'closed'
            build(exe)
            got,ties=strict(exe,w,data)
        expected=np.array([path(w,a.ravel())[1]>1e-8 for a in data.reshape(-1,40,2)])
        np.testing.assert_array_equal(got.ravel(),expected)
        self.assertEqual(ties,1)

    def test_reference(self):
        rows=np.array([[4902794,0,194,16,21,17,19,0,1],
                       [4808102,0,660,23,33,10,15,0,1]])
        np.testing.assert_array_equal(matrix(rows)@WEIGHTS,[37,37])
