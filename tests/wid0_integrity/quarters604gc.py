# SPDX-License-Identifier: GPL-3.0-or-later
"""Certify feasibility of fixed temporal weights on stored score differences."""
from fractions import Fraction as Q
from scipy.optimize import linprog
from window604gb import fy,f,h,np,rivals,contributions


# Fixed certificate keyed by seed and zero-based rival index in sorted order.
CERT={
    'native':{(4808152,19):86823,(4808152,45):341478,
              (4801966,34):437516,(4904735,41):134182},
    'flat':{(4808152,19):188909,(4808152,45):202184,
            (4801966,10):585798,(4904735,41):23109}}


def verify(rows,weights):
    """Exact linear combinations of supplied binary floating-point entries."""
    if (not weights or len(rows)!=len(weights) or min(weights)<0 or sum(weights)<=0
            or any(int(n)!=n for n in weights) or len({len(row) for row in rows})!=1):
        raise ValueError('invalid certificate')
    active=[(int(n),row) for n,row in zip(weights,rows) if n]
    return [sum(n*Q(float(x)) for (n,_),x in zip(active,col))/sum(weights)
            for col in zip(*(row for _,row in active))]


def certify(matrix):
    m=np.array(matrix,dtype=float)
    if m.ndim!=2 or not m.size or not np.isfinite(m).all():
        raise ValueError('need finite nonempty matrix')
    n,k=m.shape
    # Maximize the worst margin subject to simplex weights.
    result=linprog([0]*k+[-1],np.column_stack((-m,np.ones(n))),np.zeros(n),
                   [[1]*k+[0]],[1],bounds=[(0,None)]*k+[(None,None)],method='highs')
    if not result.success:
        raise RuntimeError(result.message)
    # The solver only suggests a witness. Check the signs independently.
    for primal,v,rows in [(True,result.x[:-1],m.T),(False,-result.ineqlin.marginals,m)]:
        for digits in (6,9,12):
            weights=[round(float(a)*10**digits) for a in v]
            values=verify(rows,weights)
            if (min(values)>0 if primal else max(values)<=0):
                return primal,weights,values
    raise ArithmeticError('uncertified sign near zero')


def groups(target,words,obs,used):
    labels=np.array([h.labels(x) for x in words+[target]])
    z=obs[np.arange(40),:,labels]
    rows=contributions(z,h.weights(),used).reshape(len(labels),4,10).sum(axis=2)
    delta=rows[-1]-rows[:-1]
    direct=np.array([h.score(x,obs,used).sum() for x in words+[target]])
    np.testing.assert_allclose(delta.sum(axis=1),direct[-1]-direct[:-1],atol=1e-8,rtol=0)
    return delta


def study(replay=fy.report):
    data={'native':[],'flat':[]}
    seen=set()
    def collect(seed,record):
        target,options,shared,corr,used,raw=record
        assert seed not in seen
        seen.add(seed)
        words=sorted(rivals(target,options)['union'])
        if not words:
            return
        for name,obs in [('native',corr),('flat',raw)]:
            for idx,row in enumerate(groups(target,words,obs,used)):
                data[name].append((seed,idx,f.fr.t.distance(target,words[idx]),row))
    replay(collect)
    assert len(seen)==10
    for name,records in data.items():
        assert len(records)==561
        core=[r for r in records if r[0]==4801966 or sum(r[-1])>0]
        assert len(core)==559
        fixed=CERT[name]
        weights=[fixed.get((seed,i),0) for seed,i,_,_ in core]
        assert sum(weights)==sum(fixed.values())
        check=verify([r[-1] for r in core],weights)
        assert max(check)<(-21 if name=='native' else -41)
        print(name,'fixed certificate',list(map(float,check)))
        for label,selected in [('retain',core),('all',records)]:
            ok,weights,values=certify([x[-1] for x in selected])
            print(name,label,len(selected),ok)
            if ok:
                print('weights',weights,'min',float(min(values)))
            else:
                for n,(seed,idx,dist,row) in zip(weights,selected):
                    if n:
                        print('constraint',seed,idx,dist,n,row.tolist())
                print('normalized combination',list(map(float,values)))
                break


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    study()
