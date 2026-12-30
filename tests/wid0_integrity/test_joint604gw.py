# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from joint604gw import np,choices,SITES,DIMS,setup,adjusted,matched,h,soft_bits,margins,check,gp


class Joint(TestCase):
    def test_masks(self):
        u=np.zeros((40,15))
        u[:,7]=1
        self.assertEqual(DIMS,(128,64,128))
        for site,rows,n in zip(SITES,choices(u),DIMS):
            self.assertEqual(len(np.unique(rows,axis=0)),n)
            np.testing.assert_array_equal(rows[0],u[site])
            np.testing.assert_array_equal(rows[-1],gp.additions(u)[3,site])

    def test_cuts(self):
        rng=np.random.default_rng(604)
        used=rng.integers(0,2,(40,15))
        used[:,7]=1
        z=rng.normal(size=(40,15,4))+1j*rng.normal(size=(40,15,4))
        t='a3ee3b65d1'
        w='0000240060'
        train='0123456789'
        record=(t,[(train,w,w)],None,z,used,z.conj())
        rows=rng.integers(0,DIMS,(80,3))
        arms=choices(used)
        for obs,terms in zip([z,z.conj()],setup(record,0)):
            predicted=margins(t,w,terms,rows)
            direct=[]
            for row in rows:
                m=used.copy()
                for i,a,j in zip(SITES,arms,row):
                    m[i]=a[j]
                soft=soft_bits(matched(obs,m,h.labels(train)))
                np.testing.assert_allclose(adjusted(terms,row),soft,atol=1e-9,rtol=0)
                direct.append(check(t,soft)-check(w,soft))
            np.testing.assert_allclose(predicted,direct,atol=1e-8,rtol=0)
            np.testing.assert_array_equal(predicted>=-1e-8,np.array(direct)>=-1e-8)
