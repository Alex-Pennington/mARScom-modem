# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate the word 9 sampling slope from earlier tracking and check recovery use."""
from paths604fi import EDIT, e, patch, Path, TemporaryDirectory
from stop604fb import damage
import os

EARLY = r"""
        auto switch604fi=[this](long offset,const char* name) {
            if (!flat604 && std::getenv(name)) {
                const double rate=std::stod(std::getenv(name));
                const long pivot=data_start_sym_+offset;
                const double before=spos(pivot);
                t0f_+=double(pivot)*sps_*(rate_-rate);
                rate_=rate;
                if(std::abs(spos(pivot)-before)>1e-9)
                    throw std::runtime_error("clock pivot moved");
            }
        };
        if (!flat604 && std::getenv("FO604FI")) {
            const double freq=std::stod(std::getenv("FO604FI"));
            const double anchor=spos(data_start_sym_)+phase_offset_;
            h_last_*=std::polar(1.,-2*M_PI*(freq-fo_)*anchor/fs_);
            fo_=freq;
        }
        switch604fi(std::getenv("PIVOT604FI") ? 9*1280 : 0,"EARLY604FI");
"""


def modify(f,replace):
    rx=f.with_name('appd_rx.h')
    k='        r.data_start_sample = spos((double)data_start_sym_);'
    replace(rx,k,EARLY+k)
    replace(f,'    double clock_ratio;','    double clock_ratio;\n    std::function<void()> change;')
    replace(f,'inline void decode_walsh(const WalshInput& in,','inline void decode_walsh(WalshInput in,')
    replace(rx,'return recovery_path_delay(); }, rate_}, r);',
            'return recovery_path_delay(); }, rate_, [&]() { switch604fi(9*1280,"LATE604FI"); }}, r);')
    k='        const double recovery_timing = tau;'
    replace(f,k,r"""
        if(pos==in.start_sym+9*1280){
            in.change();
            if(!flat604 && std::getenv("LATE604FI"))
                in.clock_ratio=std::stod(std::getenv("LATE604FI"));
        }
"""+k)
    k='        if (weak_block && v != refined) break;'
    replace(f,k,r"""
        std::fprintf(stderr,"Gate %d %ld %d %d %d %a\n",int(flat604),
            (pos-in.start_sym)/1280-1, int(recovery_delay_measured),recovery_delay,
            int(!weak_block && bq<0.32 && ip->input_bits==40 && alt_wins),in.clock_ratio);
"""+k)


def extract(raw):
    lines=[]
    gates=[[],[]]
    for line in raw.splitlines(keepends=True):
        if line.startswith(b'Gate '):
            _,arm,j,measured,delay,entered,rate=line.split()
            g=gates[int(arm)]
            assert int(j)==len(g)
            g.append((int(measured),int(delay),int(entered),float.fromhex(rate.decode())))
        else:
            lines.append(line)
    data=e.parse(b''.join(lines))
    for (_,blocks),rows in zip(data,gates):
        assert len(blocks)==len(rows)
        for (_,bq,alt,_,_),(_,_,entered,_) in zip(blocks,rows):
            assert entered==int(.25<=bq<.32 and alt)
    return data,gates


def trial(d,m,early=None,late=None,freq=None,pivot=False):
    t=[4805360,-5,75,20,.5,6,450,2550,'dual']
    with patch.dict(os.environ,{}):
        for k,v in [('EARLY604FI',early),('LATE604FI',late),('FO604FI',freq),
                    ('PIVOT604FI',1.0 if pivot else None)]:
            if v is None:
                os.environ.pop(k,None)
            else:
                os.environ[k]=v.hex()
        result,log=e.run(d,d/'probe',t,10*m+1)
    ref,arms,wave=result
    assert (wave==log[:len(wave)])==(m==0) and wave[18944*8:]==log[18944*8:len(wave)]
    data,gates=extract(log[len(wave):])
    q,b=data[0]
    arm=arms[0]
    assert ''.join(w[4][-1] for w in b[:arm[4]])[:len(arm[-1])]==arm[-1]
    assert all(g[-1]==(late if late is not None and i>=9 else q[3])
               for i,g in enumerate(gates[0]))
    return (ref,arms[1],wave,data[1],gates[1]),arm,q,b,gates[0]


def verify(arm,ref,blocks,exact):
    n=12 if exact else 9
    assert arm[:5]==[1,1,int(exact),424 if exact else -1,n]
    assert arm[-1]==ref[:90 if not exact else 106]
    assert len(blocks)==(12 if exact else 10)
    w=blocks[9]
    assert damage(ref,9,w[4])[0]==((15,0,0) if exact else (19,18,18))
    assert abs(w[1]-(.2872395 if exact else .239278))<.000002


def payload_errors(ref,arm):
    bits=arm[-1]
    assert len(bits)<=len(ref)
    return [(int(x,16)^int(y,16)).bit_count() for x,y in
            ((ref[j:min(j+10,len(bits))],bits[j:j+10]) for j in range(0,len(bits),10))]


def report(only=None):
    edit=EDIT.replace('long end=mask604==1','long end=mask604==0 ? 0 : mask604==1')
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        with patch.object(e.tr,'EDIT',edit):
            e.tr.build(d/'probe',modify=modify)
        src=[trial(d,m) for m in (0,1)]
        assert src[0][0][0]==src[1][0][0] and src[0][0][2][18944*8:]==src[1][0][2][18944*8:]
        for m,native in enumerate(src):
            q=native[2]
            other=src[1-m][2]
            rate,freq=other[3],other[2]
            cases={'native':{},'self':dict(early=q[3],late=q[3],freq=q[2]),
                   'freq':dict(freq=freq),'rate':dict(early=rate),
                   'both':dict(early=rate,freq=freq),'oracle':dict(early=1.000020),
                   'pivot':dict(early=rate,pivot=True),'late':dict(late=rate),
                   'early':dict(early=rate,pivot=True,late=q[3])}
            obs={}
            for tag,kw in cases.items():
                if only and tag not in only:
                    continue
                z=native if not kw else trial(d,m,**kw)
                fixed,arm,lock,b,g=z
                obs[tag]=z
                assert fixed==native[0] and (tag!='self' or z==native)
                assert lock[2]==kw.get('freq',q[2]) and lock[3]==kw.get('early',q[3])
                assert lock[:2]==q[:2] and lock[5]==q[5] and lock[8:]==q[8:]
                if tag in ('late','early'):
                    control=obs['native' if tag=='late' else 'pivot']
                    assert b[:9]==control[3][:9] and b[9][0][0]==control[3][9][0][0]
                w=b[9]
                errs=payload_errors(fixed[0],arm)
                print(m,tag,'payload',[(j,x) for j,x in enumerate(errs) if x],
                      'path calls',[(j,x[1]) for j,x in enumerate(g) if x[2]],'start',round(lock[4]+lock[5],6),'tau',round(w[0][0][1],6),
                      'quality',round(w[1],6),'alt',w[2],'gate',g[9][:3],
                      'entries',[j for j,x in enumerate(g) if x[2]],'end',arm[2:5],
                      'errors',damage(fixed[0],9,w[4])[0],flush=True)
                assert g[9][:3]==(0,0,0) and w[2]==0
                if tag in ('early','late','oracle'):
                    assert arm[:5]==[1,1,1,424,12]
                    mixed_bad=(m==0)==(tag=='early')
                    expected=13 if tag=='oracle' else 23 if mixed_bad else 0
                    assert errs[9]==expected
                    assert sum(errs)==expected, errs
                    assert [j for j,x in enumerate(g) if x[2]]==([10] if tag=='oracle' else [])
                if tag in ('native','self','freq','rate','both','pivot'):
                    verify(arm,fixed[0],b,bool(m) if tag in ('rate','both','pivot') else not m)
                    assert g[9][:3]==(0,0,0)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
