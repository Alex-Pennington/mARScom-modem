# SPDX-License-Identifier: GPL-3.0-or-later
"""Replay every subset of changed energy selections on native tracking state."""
import paths604fi as p
from paths604fi import Path, TemporaryDirectory, CASES, patch, e, sets


def modify(f,replace):
    p.modify(f,replace)
    rx=f.with_name('appd_rx.h')
    replace(rx,'if(last604==8 && family604>0 && family604<8)',
            'if(family604>0 && family604<(last604==8 ? 8 : 16))')
    key='                if(transfer604 && (!family604 || (family604 & use)))'
    replace(f,key,'''                if(transfer604 && family604>=16){
                    bool active=base604fi[2*i+(use==4)][o]!=0;
                    unsigned char bit=bank604[2*i+1][o];
                    return active != (use==4 && (bit & (family604-16))!=0);
                }
'''+key)


def switches(a,b):
    assert len(a)==len(b)==40
    delta=bytearray(1200)
    changes=[]
    # Bound control replays to 32. Group by position if more than five fingers differ.
    grouped=sum(len(x^y) for (_,x),(_,y) in zip(a,b))>5
    for i,((_,x),(_,y)) in enumerate(zip(a,b)):
        if grouped and x!=y:
            assert len(changes)<5
            for j in x^y:
                delta[(2*i+1)*15+j+7]=1<<len(changes)
            changes.append((i,sorted(x^y),'toggle'))
            continue
        for j in sorted(x^y):
            assert -7<=j<=7 and j and len(changes)<7
            delta[(2*i+1)*15+j+7]=1<<len(changes)
            changes.append((i,j,'add' if j in y else 'drop'))
    return changes,delta


def check(d,case):
    order,label,seed,sign=case
    lo,hi=(300,2700) if label=='WWW' else (450,2550)
    t=[seed,-5,75*sign,20*sign,.5,6,lo,hi,'dual']
    saved={m:p.run(d,t,order,m) for m in (1,3)}
    a,b=saved.values()
    assert a[0][0]==b[0][0] and a[1]==b[1] and a[0][2][:8832*8]==b[0][2][:8832*8]
    assert a[3][-1][0][0]==b[3][-1][0][0]
    for m,src in saved.items():
        (q,own),end=src[3][-1]
        donor=saved[4-m][3][-1][0][1]
        native=sets(own)
        p.write(d,'base.bin',native)
        powers=donor[2][0][0][6::3]
        (d/'power.bin').write_bytes(e.struct.pack('=15d',*powers))
        power=p.run(d,t,order,m,8)
        assert power[:3]==src[:3] and power[3][-1]==src[3][-1]
        swapped=power[3][8][0][1]
        assert swapped[2][0][0][6::3]==powers
        changes,delta=switches(native,sets(swapped))
        print(seed,m,changes,flush=True)
        (d/'target.bin').write_bytes(delta)
        last=15+(1<<len(changes))
        obs=p.run(d,t,order,m,last)
        assert obs[:3]==src[:3] and obs[3][-1]==src[3][-1]==obs[3][16]
        assert obs[4][last]==power[4][8] and obs[3][last][0][1][2][4]==swapped[2][4]
        ref=src[0][0]
        if seed==4805682 and m==1:
            assert changes==[(0,-3,'add'),(0,-1,'add'),(0,1,'add'),(22,-1,'add')]
            assert (int(ref,16)^int(obs[4][last],16)).bit_count()==25
        for k in range(16,last+1):
            (lock,blocks),stop=obs[3][k]
            payload=obs[4][k]
            assert lock==q and stop==end and blocks[:2]==own[:2]
            assert blocks[2][:4]==own[2][:4] and blocks[3:]==own[3:]
            assert payload[:20]==ref[:20] and payload[30:]==ref[30:]
            if seed==4902120:
                assert payload==ref
            print(k-16,'error bits',e.distance(blocks[2][4],[ref[20:30]]*3),
                  'same payload as power',payload==power[4][8],flush=True)


def report():
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        with patch.object(e.tr,'EDIT',p.EDIT):
            e.tr.build(d/'probe',modify=modify)
        for i in (0,3):
            check(d,CASES[i])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
