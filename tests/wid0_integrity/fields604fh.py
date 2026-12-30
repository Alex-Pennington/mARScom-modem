# SPDX-License-Identifier: GPL-3.0-or-later
"""Hold loop state fixed while exchanging gains or powers. Shift clock pivot."""
import state604fg as fg
from state604fg import e, patch, prepare, observe, CASES, damage, count


def group(j):
    return 1 if j==1 else 2 if j<4 else 8 if j%3==0 else 4


def split_fields(d,t,order):
    saved={m:prepare(d,t,order,m) for m in (1,3)}
    assert saved[1][0][2][:8832*8]==saved[3][0][2][:8832*8]
    assert saved[1][1]==saved[3][1] and saved[1][0][0]==saved[3][0][0]
    for m in saved:
        result,low,trials,flat=observe(d,t,order,m,True)
        assert (result,low,flat)==(*saved[m][:2],saved[m][3])
        assert trials[-1]==trials[0]==saved[m][2][-1]
        (q,own),end=trials[-1]
        (q2,donor),other=saved[4-m][2][-1]
        assert q==q2 and end==other and end[:2]==[1,4*len(result[0])]
        assert trials[15][0][1][2:]==donor[2:] and trials[15][1]==other
        for k in (0,4,8,12,7,11,15):
            (lock,b),stop=trials[k]
            assert q==lock and b[:2]==own[:2]
            for j,x in enumerate(b[2][0][0]):
                assert x==(donor if k&group(j) else own)[2][0][0][j]
            later=[w[4] for w in b[3:]]!=[w[4] for w in own[3:]]
            print(t[0],m,k,'vs donor',e.distance(b[2][4],donor[2][4]),
                  'vs F',e.distance(b[2][4],trials[12][0][1][2][4]),
                  'errors',damage(result[0],2,b[2][4])[0],
                  'stop',stop,'later',later,flush=True)


def pivot(d,t,order):
    saved={m:observe(d,t,order,m) for m in (0,1)}
    assert saved[0][1]==saved[1][1] and saved[0][0][0]==saved[1][0][0]
    for m,native in saved.items():
        a=native[2][-1][0][0]
        for k in (0,1):
            rate=saved[m^k][2][-1][0][0][3]
            with patch.dict(e.os.environ,{'SLOPE604FG':'1','RATE604FG':rate.hex(),
                                          'FREQ604FG':a[2].hex()}):
                obs=observe(d,t,order,m)
            assert k or obs==native
            (ref,arms,wave),low,trials,flat=obs
            assert (ref,arms[1],wave,low,flat)==(native[0][0],native[0][1][1],
                                                 native[0][2],native[1],native[3])
            (q,b),end=trials[-1]
            assert q[:3]==a[:3] and q[3]==rate and q[5:]==a[5:]
            assert abs(q[4]-a[4]+9*5120*(rate-a[3]))<1e-9
            print(t[0],m,k,end,'start shift',q[4]-a[4],'errors',count(ref,arms[0][-1]),
                  'changed earlier',[j for j,w in enumerate(b[:9])
                                     if w[4] and damage(ref,j,w[4])[0][-1]],
                  'word9', (b[9][0][0][1],b[9][1],damage(ref,9,b[9][4])[0])
                  if len(b)>9 and b[9][4] else None,flush=True)


def report():
    edit=e.tr.EDIT.replace('start(2),low.end(),y.begin()+start(2)',
                           'start(2)-128,low.end(),y.begin()+start(2)-128').replace(
                           'long end=mask604==1','long end=mask604==0 ? 0 : mask604==1')
    slope=fg.SLOPE.replace('double(data_start_sym_)','double(data_start_sym_+9*1280)')
    code=e.SET.replace('if(flags&4) for','if(flags&12) for').replace(
        'g[j]=cplx','if(flags&4) g[j]=cplx').replace(
        'pw[j]=state','if(flags&8) pw[j]=state').replace('family604 : 7','family604 : 15')
    loop=e.LOOP.replace('? -1 : 7','? -1 : 15').replace('r=base604;',
        'if(family604>0 && !(family604==4 || family604==8 || family604==12 || '
        'family604==7 || family604==11 || family604==15)) continue; r=base604;')
    with e.TemporaryDirectory() as tmp:
        d=e.Path(tmp)
        e.os.environ.pop('SLOPE604FG',None)
        with patch.object(e.tr,'EDIT',edit),patch.object(fg,'SLOPE',slope), \
             patch.object(e,'SET',code),patch.object(e,'LOOP',loop):
            e.tr.build(d/'probe',modify=fg.modify)
        for i in (0,2,3,1):
            order,label,seed,sign=CASES[i]
            lo,hi=(300,2700) if label=='WWW' else (450,2550)
            t=[seed,-5,75*sign,20*sign,.5,6,lo,hi,'dual']
            (pivot if i==1 else split_fields)(d,t,order)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
