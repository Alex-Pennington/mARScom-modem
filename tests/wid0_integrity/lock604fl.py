# SPDX-License-Identifier: GPL-3.0-or-later
"""Transfer payload acquisition parameters between native and quiet preambles."""
from native604fk import CASES, archive
from paths604fi import EDIT, PAYLOAD, e, parse, patch, TemporaryDirectory, Path
from stop604fb import damage, count
import math
import sys

INIT = r"""
            const auto rate604=rate_,fo604=fo_,time604=t0f_,ph604=phase_offset_;
            const auto gain604=h_last_;
            auto reset604=[&](){
                rate_=rate604; fo_=fo604; t0f_=time604;
                phase_offset_=ph604; h_last_=gain604;
            };
"""
PRE = r"""
                reset604();
                if(family604>=0){
                    double q[10];
                    auto file=std::fopen(std::getenv(family604 ? "DONOR604FC" : "SELF604FC"),"rb");
                    if(!file || std::fread(q,sizeof(double),10,file)!=10)
                        throw std::runtime_error("fit bank unavailable");
                    std::fclose(file);
                    const int k=family604 ? family604 : 15;
                    const double old=spos(data_start_sym_);
                    if(k&1) rate_=q[3];
                    if(k&2) fo_=q[2];
                    t0f_+=((k&4)? q[4]:old)-spos(data_start_sym_);
                    if(k&4) phase_offset_=q[5];
                    double source_freq=(k&8)? q[2]:fo604;
                    double origin=(k&8)? q[4]+q[5]:old+ph604;
                    if(k&8) h_last_=cplx(q[6],q[7]);
                    h_last_*=std::polar(1.,-2*M_PI*(fo_-source_freq)*origin/fs_);
                }
                std::fprintf(stderr,"Fit %d %a %a %a %a %a %a\n",family604,rate_,fo_,
                    spos(data_start_sym_),phase_offset_,h_last_.real(),h_last_.imag());
"""
GATE = r"""
        if (!flat604)
            std::fprintf(stderr,"Call %d %ld %d\n",family604,(pos-in.start_sym)/1280-1,recovery_delay);
"""


def modify(f,replace):
    loop=INIT+e.LOOP.replace('? -1 : 7','? -1 : 15').replace('DECODE604',PRE+'DECODE604'+PAYLOAD)
    with patch.object(e,'LOOP',loop+'\n            reset604();'),patch.object(e,'SET',''):
        e.modify(f,replace)
    key='            if (recovery_delay)\n                refined = walsh_recover'
    replace(f,key,GATE+key)


def expected(a,b,k):
    rate=(b if k&1 else a)[3]
    freq=(b if k&2 else a)[2]
    timing=(b if k&4 else a)[4:6]
    source=b if k&8 else a
    phi=-2*math.pi*(freq-source[2])*(source[4]+source[5])/9600
    h=complex(*source[6:8])*complex(math.cos(phi),math.sin(phi))
    return (rate,freq,*timing,h.real,h.imag)


def run(d,t,order,m,swap=False):
    env={'SELF604FC':str(d/str(m)),'DONOR604FC':str(d/str(1-m))}
    with patch.dict(e.os.environ,env):
        if not swap:
            e.os.environ.pop('DONOR604FC')
        result,log=e.run(d,d/'probe',t,10*m+order)
    ref,arms,wave=result
    low=log[:len(wave)]
    assert (wave==low)==(m==0) and wave[18944*8:]==low[18944*8:]
    body,fit,calls=[],{},{}
    for row in log[len(wave):].splitlines(keepends=True):
        if row.startswith(b'Fit '):
            _,k,*v=row.decode().split()
            if int(k)>=0:
                fit[int(k)]=tuple(map(float.fromhex,v))
        elif row.startswith(b'Call '):
            _,k,j,delay=row.split()
            calls.setdefault(int(k),[]).append((int(j),int(delay)))
        else:
            body.append(row)
    trials,flat,out=parse(b''.join(body))
    q=trials[-1][0][0]
    assert out[-1]==arms[0][-1] and trials[-1][1]==arms[0][2:5]
    if not swap:
        (d/str(m)).write_bytes(e.struct.pack('=10d',*q))
    return result,low,flat,trials,out,fit,calls


def check(d,case,record):
    order,seed,sign,level,lo,hi=case
    t=[seed,-5,75*sign,20*sign,.5,level,lo,hi,'dual']
    saved=[run(d,t,order,m) for m in (0,1)]
    native,quiet=saved
    ref,arms,wave=native[0]
    if record:
        assert ref==record[1] and t==record[0][:9] and arms[0]==record[2][0][:5]+record[2][0][-1:]
    assert ref==quiet[0][0] and native[1]==quiet[1]
    for m in (0,1):
        src,donor=saved[m],saved[1-m]
        obs=run(d,t,order,m,True)
        assert obs[:3]==src[:3]
        trials,out,fit,calls=obs[3:]
        assert trials[-1]==trials[0]==src[3][-1] and calls.get(0)==calls.get(-1)
        (a,own),end=trials[-1]
        (b,other),stop=donor[3][-1]
        assert end==stop==[1,len(ref)*4,len(own)]
        assert count(ref,out[-1])==((24 if seed==4805682 and m==0 else 0),'')
        print(seed,m,'fit',a,'native calls',calls.get(-1,[]),flush=True)
        for k in range(16):
            assert len(fit[k])==6
            assert max(abs(x-y) for x,y in zip(expected(a,b,k),fit[k]))<1e-9
            (_,rows),status=trials[k]
            same=out[k]==donor[4][-1] and status==stop
            prior=out[k][:20]==out[-1][:20]
            rest=out[k][30:]==out[-1][30:]
            word=rows[2] if len(rows)>2 else None
            print(k,count(ref,out[k]),status,'donor',same,'prior/rest',prior,rest,
                  'word',word and round(word[1],6),word and word[4] and damage(ref,2,word[4])[0],
                  'calls',calls.get(k,[]),flush=True)


def report():
    records=archive(Path(sys.argv[1])) if len(sys.argv)>1 else {}
    edit=EDIT.replace('long end=mask604==1','long end=mask604==0 ? 0 : mask604==1')
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        with patch.object(e.tr,'EDIT',edit):
            e.tr.build(d/'probe',modify=modify)
        for case in CASES[:2]:
            check(d,case,records.get(case[1]))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
