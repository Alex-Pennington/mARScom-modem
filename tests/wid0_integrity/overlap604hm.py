# SPDX-License-Identifier: GPL-3.0-or-later
"""Check dependence on edit overlap and adjacent matching training sources."""
from fractions import Fraction
from collections import Counter
from wider604hl import (np,h,rake,strict,edits,indices,distance,TemporaryDirectory,
                        build,Path)
from frames604fy import FRESH as PANEL,dual,f

FRESH=[row for row in PANEL if row[1][0]==4808102]
BASE=((22,11,15),(33,10,15),(7,14,15))
SHIFTS=(0,-1,1)


def shifted(opts,w,shift):
    where=[i for i,(_,x,y) in enumerate(opts) if x==y==w]
    pos=[k*len(where)//4+shift for k in (1,2,3)]
    if min(pos)<0 or max(pos)>=len(where):
        raise ValueError('source outside list')
    return [where[i] for i in pos]


def rate(words,wins,original):
    if len(words)!=len(set(words)) or len(wins)!=len(words):
        raise ValueError('expected distinct paired edits')
    keep=[int(win) for x,win in zip(words,wins) if x not in original]
    if not keep:
        raise ValueError('no unseen edit')
    return Fraction(sum(keep),len(keep))


def table(r,exe,recheck=False):
    t,opts,c,corr,used,raw=r
    words=(t,opts[0][1],opts[4][1])
    assert [(distance(t,w),c[w]) for w in words]==[(0,113),(23,660),(16,127)]
    assert all(opts[i][1]==opts[i][2] for i in (0,4))
    original={x:(a,b) for x,a,b in opts}
    assert len(original)==len(opts)==1536
    results={}
    seen=Counter()
    for shift in SHIFTS:
        rows=[]
        for j,w in enumerate(words):
            where=shifted(opts,w,shift)
            if not shift:
                assert where==indices(opts,w)
            pools=[edits(opts[i][0]) for i in where]
            for pool in pools:
                seen.update(pool)
            overlaps=[len(set(g)&original.keys()) for g in pools]
            if shift or recheck:
                soft=np.stack([rake(z,used,h.labels(x)).reshape(40,2)
                               for i,g in zip(where,pools) for x in [opts[i][0]]+g
                               for z in (corr,raw)]).reshape(3,41,2,40,2)
                wins,ties=strict(exe,w,soft)
                assert not ties and wins[:,0].all()
                joint=wins[:,1:].all(axis=2)
                for g,bits in zip(pools,joint):
                    for x,keep in zip(g,bits):
                        if x in original:
                            assert bool(keep)==(original[x]==(w,w))
                counts=tuple(map(int,joint.sum(axis=1)))
                rates=[rate(g,bits,original) for g,bits in zip(pools,joint)]
            else:
                assert not any(overlaps)
                counts=BASE[j]
                rates=[Fraction(n,40) for n in counts]
            if not shift:
                assert counts==BASE[j]
            print(shift,distance(t,w),where,'seen',overlaps,'all',counts,'unseen',*rates,flush=True)
            rows.append((counts,rates))
        results[shift]=rows
    assert len(seen)==1080 and max(seen.values())==1
    print('unique edits',len(seen),'original matches',len(set(seen)&original.keys()))
    return results


def differences(results,col):
    return np.array([[a-b for a,b in zip(rows[0][col],rival[col])]
                     for rows in results.values() for rival in rows[1:]],dtype=object)


def certify(matrix):
    # A convex combination of the original two rows precludes strict wins.
    # The third coordinate ties both and wins against all four shifted rows.
    assert len(matrix)==6 and all(3*a+b<=0 for a,b in zip(*matrix[:2]))
    assert min(matrix[:,2])==0 and min(matrix[2:,2])>0
    return 0


def evaluate(seed,r,exe,recheck=False):
    if seed!=4808102:
        return
    results=table(r,exe,recheck)
    for col in (0,1):
        matrix=differences(results,col)
        print('all' if col==0 else 'unseen')
        print('optimal minimum',certify(matrix))
        for row in matrix:
            print(*row)


def replay(callback):
    patch=f.a.patch.object
    raw=h.OBS.replace('C603','Flat').replace('=corr[i]','=raw604fr[i]')
    with patch(h,'OBS',h.OBS+raw),patch(f,'extract',dual),patch(f,'WRONG',{4808102}):
        f.run({},FRESH,callback)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'closed'
        build(exe)
        replay(lambda s,r:evaluate(s,r,exe,True))
