# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import combinations
from unittest import TestCase
from scales604gy import Q,regions,screen,contains,constraints,limits,np


def direct(c,p,x):
    s={w:x*f-x*x*d for w,(f,d) in p.items()}
    return {w for w in c if not any(c[r]>=c[w] and s[r]>=s[w]
            and (c[r]>c[w] or s[r]>s[w]) for r in c)}


class ScaleChecks(TestCase):
    def test_crossing_and_tie(self):
        p={'t':(2,2),'w':(1,0)}
        c={'t':1,'w':1}
        reg=dict(regions(p,c))
        self.assertEqual(reg[Q(1,2)],{'t','w'})
        self.assertEqual(screen('t',c,p,True,{'t'})[0],(0,False,Q(1,2),False))
        c['t']=2
        self.assertEqual(screen('t',c,p,True,{'t'})[0],(0,False,Q(1,2),True))

    def test_single_point(self):
        p={'x':(3,4),'t':(2,2),'y':(1,0)}
        c={w:1 for w in p}
        bounds,_,novel,wrong,_,safe=screen('t',c,p,False,{'y'})
        self.assertEqual(bounds,(Q(1,2),True,Q(1,2),True))
        self.assertEqual(novel,{'x'})
        self.assertEqual(wrong,{'x','y'})
        self.assertFalse(safe)

    def test_all_pair_crossings(self):
        rng=np.random.default_rng(604)
        for _ in range(20):
            c={w:int(rng.integers(1,6)) for w in range(7)}
            p={w:tuple(map(int,rng.integers(-4,7,2))) for w in c}
            points={Q(0),Q(1)}
            for a,b in combinations(c,2):
                if p[a][1]!=p[b][1]:
                    x=Q(p[a][0]-p[b][0],p[a][1]-p[b][1])
                    if 0<x<1:
                        points.add(x)
            knots=sorted(points)
            probes=points-{Q(0)}|{(a+b)/2 for a,b in zip(knots,knots[1:])}
            actual={frozenset(direct(c,p,x)) for x in probes}
            self.assertEqual(actual,{frozenset(v) for _,v in regions(p,c)})
            for sole in [False,True]:
                interval=limits(constraints(0,0,c,p,sole))
                for x in probes:
                    front=direct(c,p,x)
                    self.assertEqual(contains(interval,x),front=={0} if sole else 0 in front)
