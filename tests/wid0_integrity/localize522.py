# SPDX-License-Identifier: GPL-3.0-or-later
"""Minimum number of shared evaluation interventions for strict wins.
Every placement is oracle-selected. This is a sensitivity audit only."""
import warnings
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from fold522 import scores, cache

families = ['5203004-27-38','5203004-29-38','5203004-15-28-38',
            '5203004-23-28-38','5153008','5193006']


def contrasts(name):
    groups = []
    for timing in ('mid','prev'):
        with np.load(cache/f'{name}-{timing}.npz') as z:
            G,B,p,q = (z[k] for k in ('G','B','penalty','power'))
            j = int(z['truth'])
            other = np.arange(len(G))!=j
            for origin in (0,5):
                rows = scores(G,B[:,:,:,:2],p,q,origin)[:,:,:2]
                groups.append(rows[j]-rows[other])
    return np.concatenate(groups)


def minimum(gaps,delta,exclude=()):
    # Add violated rival inequalities lazily. Each optimal relaxed solution
    # is a lower bound, and a full-list pass gives a matching upper bound.
    upper = np.ones(40)
    upper[list(exclude)] = 0
    active = np.argsort(gaps)[:24]
    eps = 1e-9
    for step in range(100):
        A = delta[active]*1e6
        rhs = (eps-gaps[active])*1e6
        with warnings.catch_warnings():
            warnings.filterwarnings('ignore',message='Unrecognized options.*threads')
            r = milp(np.ones(40),integrality=np.ones(40),bounds=Bounds(0,upper),
                     constraints=LinearConstraint(A,rhs,np.inf),
                     options={'threads':1,'mip_rel_gap':0,'time_limit':15})
        if r.status==2:
            return None
        if not r.success:
            raise RuntimeError(r.message)
        chosen = np.flatnonzero(r.x>.5)
        assert abs(len(chosen)-r.fun)<1e-6
        margin = gaps+delta[:,chosen].sum(1)
        if margin.min()>=eps:
            return chosen,float(margin.min())
        more = np.argsort(margin)[:24]
        new = np.union1d(active,more[margin[more]<eps])
        assert len(new)>len(active)
        active = new
    raise RuntimeError('constraint limit')


def check(name,rows):
    base = rows[:,:,0].sum(1)
    for mode,change in [('clean',rows[:,:,1]-rows[:,:,0]),('erase',-rows[:,:,0])]:
        result = minimum(base,change)
        if result is None:
            print(name,mode,'infeasible',flush=True)
            continue
        chosen,gap = result
        after = rows[:,:,0].copy()
        after[:,chosen] = rows[:,chosen,1] if mode=='clean' else 0
        assert np.isclose(after.sum(1).min(),gap,atol=1e-12,rtol=0)
        required = []
        for k in chosen:
            alt = minimum(base,change,[k])
            if alt is None or len(alt[0])>len(chosen):
                required.append(int(k))
        print(name,mode,len(chosen),chosen.tolist(),'mandatory',required,
              'min gap',round(gap,9),flush=True)


if __name__=='__main__':
    saved = []
    for name in families:
        rows = contrasts(name)
        if name.startswith('5203004'):
            saved.append(rows)
        check(name,rows)
    check('joint 5203004',np.concatenate(saved))
