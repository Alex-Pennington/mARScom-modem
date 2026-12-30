# SPDX-License-Identifier: GPL-3.0-or-later
"""Test complete tracking state and separately exchange preamble fit slopes."""
from transfer604ff import e, observe, CASES, patch, damage, count

SLOPE = r"""
        if (!flat604 && std::getenv("SLOPE604FG")) {
            const double rate=std::stod(std::getenv("RATE604FG"));
            const double freq=std::stod(std::getenv("FREQ604FG"));
            const double anchor=spos(data_start_sym_)+phase_offset_;
            t0f_+=double(data_start_sym_)*sps_*(rate_-rate);
            rate_=rate;
            h_last_*=std::polar(1.,-2*M_PI*(freq-fo_)*anchor/fs_);
            fo_=freq;
        }
"""


def modify(f,replace):
    e.modify(f,replace)
    key='        r.data_start_sample = spos((double)data_start_sym_);'
    replace(f.with_name('appd_rx.h'),key,SLOPE+key)


def prepare(d,t,order,m):
    native=observe(d,t,order,m)
    (q,b),end=native[2][-1]
    (d/str(m)).write_bytes(e.struct.pack('=49d',*b[2][0][0]))
    return native


def states(d,t,order):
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
        assert trials[7][0][1][2:]==donor[2:] and trials[7][1]==other
        for k in range(8):
            (lock,b),stop=trials[k]
            assert q==lock and b[:2]==own[:2]
            for j,x in enumerate(b[2][0][0]):
                group=1 if j==1 else 2 if j<4 else 4
                assert x==(donor if k&group else own)[2][0][0][j]
            delta=e.distance(b[2][4],donor[2][4])
            changed=[i for i in range(3,min(len(b),len(own))) if b[i][4]!=own[i][4]]
            print(t[0],m,k,delta,'damage',damage(result[0],2,b[2][4])[0],
                  'quality',round(b[2][1],6),'stop',stop,'later',changed,flush=True)


def slope(d,t,order):
    saved={m:observe(d,t,order,m) for m in (0,1)}
    assert saved[0][1]==saved[1][1] and saved[0][0][0]==saved[1][0][0]
    for m in saved:
        native=saved[m]
        a=native[2][-1][0][0]
        b=saved[1-m][2][-1][0][0]
        for k in range(4):
            rate=(b if k&1 else a)[3]
            freq=(b if k&2 else a)[2]
            with patch.dict(e.os.environ,{'SLOPE604FG':'1','RATE604FG':rate.hex(),
                                          'FREQ604FG':freq.hex()}):
                obs=observe(d,t,order,m)
            assert k or obs==native
            (ref,arms,wave),low,trials,flat=obs
            assert (ref,arms[1],wave,low,flat)==(native[0][0],native[0][1][1],
                                                 native[0][2],native[1],native[3])
            (q,blocks),end=trials[-1]
            assert q[2:4]==(freq,rate) and q[:2]==a[:2] and q[5]==a[5] and q[8:]==a[8:]
            assert abs(q[4]-a[4])<1e-9
            w=blocks[9] if len(blocks)>9 else None
            print(t[0],m,k,end,'errors and extra',count(ref,arms[0][-1]),
                  'word9',w and round(w[1],6),w and w[4] and damage(ref,9,w[4])[0],flush=True)


def report():
    edit=e.tr.EDIT.replace('start(2),low.end(),y.begin()+start(2)',
                           'start(2)-128,low.end(),y.begin()+start(2)-128').replace(
                           'long end=mask604==1','long end=mask604==0 ? 0 : mask604==1')
    with e.TemporaryDirectory() as tmp:
        d=e.Path(tmp)
        e.os.environ.pop('SLOPE604FG',None)
        with patch.object(e.tr,'EDIT',edit):
            e.tr.build(d/'probe',modify=modify)
        for i in (2,0,1):
            order,label,seed,sign=CASES[i]
            lo,hi=(300,2700) if label=='WWW' else (450,2550)
            t=[seed,-5,75*sign,20*sign,.5,6,lo,hi,'dual']
            (slope if i==1 else states)(d,t,order)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
