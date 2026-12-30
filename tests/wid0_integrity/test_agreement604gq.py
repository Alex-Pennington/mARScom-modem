# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from pathlib import Path
from tempfile import TemporaryDirectory
from agreement604gq import np,gp,build,closed,variants,shared,paired
from train603c import closed as reference


class Pairing(TestCase):
    def test_synthetic_words(self):
        rng=np.random.default_rng(604)
        data=rng.normal(size=(2,4,40,2))
        data[0,0]=0
        data[1,3]=gp.signs(gp.h.labels('0123456789'))
        with TemporaryDirectory() as tmp:
            exe=Path(tmp)/'closed'
            build(exe)
            out=closed(exe,data)
            self.assertEqual(out[1,3],'0123456789')
            for ij in np.ndindex(out.shape):
                self.assertEqual(out[ij],np.packbits(reference(data[ij].ravel())).tobytes().hex())
            with self.assertRaises(ValueError):
                closed(exe,np.full((40,2),np.nan))

    def test_offsets(self):
        center=np.zeros((40,15))
        center[:,7]=1
        masks=variants(center)
        np.testing.assert_array_equal(masks[1:10],gp.additions(center))
        for a,b in zip(masks[1:10],masks[10:]):
            for x,y in zip(a,b):
                nxt=lambda j: 0 if j==14 else (8 if j==6 else j+1)
                self.assertEqual({nxt(j) for j in np.flatnonzero(x) if j!=7},
                                 set(np.flatnonzero(y))-{7})

    def test_alignment(self):
        a=np.array([list('ttxxy'),list('ttxyx')])
        b=np.array([list('txxty'),list('txxtx')])
        self.assertEqual(shared(a),{'t':2,'x':1})
        self.assertEqual(paired('t',a,b),(1,1,1,2))
