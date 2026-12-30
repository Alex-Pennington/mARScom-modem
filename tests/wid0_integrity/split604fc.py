# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate power and gain using the extended shared input from 604fc."""
from unittest.mock import patch
import exchange604fc as e


def masks(state,nxt):
    # Used for combining before the update and energy scoring after it.
    p=state[6::3]
    q=nxt[6::3]
    assert len(p)==len(q)==15
    cutoff=2*sorted(p[:7]+p[8:])[7]
    return tuple(frozenset(j-7 for j,v in enumerate(a) if j!=7 and v>cutoff)
                 for a in (p,q))


def compare(actual,ref):
    n=0
    for j in range(40):
        def pair(blocks):
            return masks(blocks[2][0][j],blocks[2][0][j+1] if j<39 else blocks[3][0][0])
        n+=pair(actual)!=pair(ref)
    return n


def report():
    set_code=e.SET.replace('if(flags&4) for','if(flags&12) for').replace(
        'g[j]=cplx','if(flags&4) g[j]=cplx').replace(
        'pw[j]=state','if(flags&8) pw[j]=state').replace('family604 : 7','family604 : 12')
    loop=e.LOOP.replace('? -1 : 7','? -1 : 12').replace('r=base604;',
        'if(family604>0 && family604!=4 && family604!=8 && family604!=12) continue; r=base604;')
    edit=e.tr.EDIT.replace('start(2),low.end(),y.begin()+start(2)',
                        'start(2)-128,low.end(),y.begin()+start(2)-128')
    with e.TemporaryDirectory() as tmp:
        d=e.Path(tmp)
        with patch.object(e.tr,'EDIT',edit),patch.object(e,'SET',set_code),patch.object(e,'LOOP',loop):
            e.tr.build(d/'probe',modify=e.modify)
        saved={m:e.collect(d,m,128) for m in (1,3)}
        assert saved[1][0][2][:8832*8]==saved[3][0][2][:8832*8]
        assert saved[1][0][2][18944*8:]==saved[3][0][2][18944*8:]
        assert saved[1][1][-1][0]==saved[3][1][-1][0]
        for m in (1,3):
            result,trials,flat=e.collect(d,m,128,4-m)
            assert result==saved[m][0] and flat==saved[m][2]
            assert trials[-1]==trials[0]==saved[m][1][-1]
            own=trials[-1][1]
            other=saved[4-m][1][-1][1]
            for k in (0,4,8,12):
                b=trials[k][1]
                assert b[:2]==own[:2]
                for j,value in enumerate(b[2][0][0]):
                    group=0 if j<4 else 8 if j%3==0 else 4
                    assert value==(other if k&group else own)[2][0][0][j]
                delta=e.distance(b[2][4],other[2][4])
                assert k!=12 or delta==[0]*3
                print(m,k,delta,'mask changes vs self and donor',
                      compare(b,own),compare(b,other),'other changes',
                      [i for i in range(3,10) if b[i][4][-1]!=own[i][4][-1]],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
