# SPDX-License-Identifier: GPL-3.0-or-later
"""Test reciprocal selection sufficiency and the missing history control."""
from exposure604fe import CASES, e, sets, patch
from masks604fe import modify, bank
from stop604fb import damage, count


def split(raw):
    q,rest=raw.split(b'\n',1)
    trials,flat=rest.split(b'Q 1 ')
    header,flat_body=flat.split(b'\nTrial -1\n')
    flat_trace,flat_end=flat_body.split(b'Result ')
    assert len(flat_end.split())==3
    out={}
    for trial in trials.split(b'Trial ')[1:]:
        i,body=trial.split(b'\n',1)
        body,end=body.split(b'Result ')
        pair=e.parse(q+b'\n'+body+b'Q 1 '+header+b'\n'+flat_trace)
        out[int(i)]=(pair[0],list(map(int,end.split())))
    return out,flat


def observe(d,t,order,m,swap=False):
    env={'SELF604FC':str(d/str(m))}
    if swap:
        env['DONOR604FC']=str(d/str(4-m))
    with patch.dict(e.os.environ,env):
        if not swap:
            e.os.environ.pop('DONOR604FC',None)
        result,raw=e.run(d,d/'probe',t,10*m+order)
    ref,arms,wave=result
    low=raw[:len(wave)]
    assert wave[18944*8:]==low[18944*8:] and (wave==low)==(m==0)
    trials,flat=split(raw[len(wave):])
    (q,b),end=trials[-1]
    assert end==arms[0][2:5]
    assert ''.join(x[4][-1] for x in b[:end[2]])[:len(arms[0][-1])]==arms[0][-1]
    if not swap:
        (d/str(m)).write_bytes(bank(sets(b)))
    return result,low,trials,flat


def check(d,order,label,seed,sign):
    lo,hi=(300,2700) if label=='WWW' else (450,2550)
    t=[seed,-5,75*sign,20*sign,.5,6,lo,hi,'dual']
    saved={m:observe(d,t,order,m) for m in ((0,1,3) if seed==4805360 else (1,3))}
    assert saved[1][0][2][:8832*8]==saved[3][0][2][:8832*8]
    assert saved[1][2][-1][0][0]==saved[3][2][-1][0][0]
    assert all(z[1]==saved[1][1] and z[0][0]==saved[1][0][0] for z in saved.values())
    if seed==4805360:
        for m,((ref,arms,wave),low,trials,flat) in saved.items():
            (q,b),end=trials[-1]
            print(seed,m,end,'payload count',count(ref,arms[0][-1]),
                  'lock',q[:5],flush=True)
            for i,(_,quality,alt,pending,w) in enumerate(b):
                print(i,round(quality,6),alt,pending,
                      damage(ref,i,w) if w else None, w and w[0]!=w[2],flush=True)
            if m==0:
                assert e.tr.errors(ref,arms[0])==[0]*11
            else:
                assert end==[0,-1,9]
        return
    for m in (1,3):
        result,low,trials,flat=observe(d,t,order,m,True)
        base=saved[m]
        assert result==base[0] and low==base[1] and flat==base[3]
        assert trials[0]==trials[-1]==base[2][-1]
        (q,own),end=trials[-1]
        assert end[:2]==[1,len(result[0])*4]
        donor=saved[4-m][2][-1][0][1]
        for k in (0,2,4,6,7):
            (lock,b),stop=trials[k]
            assert lock==q and b[:2]==own[:2] and b[2][0][0]==own[2][0][0]
            delta=e.distance(b[2][4],donor[2][4])
            changes=[i for i in range(3,min(len(b),len(own))) if b[i][4][-1]!=own[i][4][-1]]
            print(seed,m,k,delta,'errors',damage(result[0],2,b[2][4])[0],
                  'end',stop,'other',changes,flush=True)


def report():
    edit=e.tr.EDIT.replace('start(2),low.end(),y.begin()+start(2)',
                           'start(2)-128,low.end(),y.begin()+start(2)-128').replace(
                           'long end=mask604==1','long end=mask604==0 ? 0 : mask604==1')
    with e.TemporaryDirectory() as tmp:
        d=e.Path(tmp)
        with patch.object(e.tr,'EDIT',edit):
            e.tr.build(d/'probe',modify=modify)
        for case in CASES:
            check(d,*case)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
