# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase
from itertools import product
from masks604go import np,frontier,margins,screen,h,matched,soft_bits,gn,check,signs


class CommonMasks(TestCase):
    def test_frontier(self):
        rng=np.random.default_rng(604)
        for n in [0,1,5,64,200]:
            x=rng.integers(-2,3,(n,4))
            if n>1:
                x[-1]=x[0]
            keep=frontier(x)
            brute={i for i,v in enumerate(x) if not np.all(x[:i]==v,axis=1).any()
                   and not (np.all(x>=v,axis=1)&np.any(x>v,axis=1)).any()}
            self.assertEqual(set(keep),brute)
        with self.assertRaises(ValueError):
            frontier(np.array([[np.nan,2.]]))

    def test_conflicting_constraints(self):
        stock=np.array([-2.,-2.])
        gains=[np.array([[3.,0.],[0.,3.]]),np.zeros((1,2)),np.zeros((1,2))]
        self.assertTrue((stock+gains[0].max(axis=0)>0).all())
        self.assertEqual(len(screen(stock,gains)[0]),0)
        gains[2][0]+=2
        rows,low=screen(stock,gains,block=1)
        np.testing.assert_array_equal(rows,[[0,0,0],[1,0,0]])
        np.testing.assert_array_equal(low,[0.,0.])
        rows2,_=screen(np.array([-1.]),[g[:,:1] for g in gains],rows=rows[1:])
        np.testing.assert_array_equal(rows2,rows[1:])

    def test_metrics_against_full_sum(self):
        target='0fe32d6754'
        t=h.labels(target)
        rng=np.random.default_rng(604)
        frames=[rng.normal(size=(40,3,4))+1j*rng.normal(size=(40,3,4)) for _ in range(2)]
        words=[['abcdef0123','000001aaaa'],['add90312be']]
        stock=np.tile([0,1,0],(40,1))
        base=[soft_bits(matched(z,stock,t)) for z in frames]
        parts=[gn.contributions(z,t) for z in frames]
        triple=(2,8,33)
        masks=gn.subsets(stock[0])
        sites={i:(masks,np.hstack([soft_bits(masks@a[i])*signs(t[i])
                                   for a in parts])) for i in triple}
        origin,gains=margins(t,base,sites,triple,words)
        brute=[]
        for row in product(range(4),repeat=3):
            edit=stock.copy()
            edit[list(triple)]=masks[list(row)]
            predicted=origin+sum(g[j] for g,j in zip(gains,row))
            actual=[]
            for z,ws in zip(frames,words):
                soft=soft_bits(matched(z,edit,t))
                actual.extend([check(target,soft)-check(w,soft) for w in ws])
            np.testing.assert_allclose(predicted,actual,atol=1e-9,rtol=0)
            if min(actual)>=-1e-8:
                brute.append(row)
        self.assertEqual(list(map(tuple,screen(origin,gains,block=7)[0])),brute)
