# SPDX-License-Identifier: GPL-3.0-or-later
"""Record acquisition, tracking state and 40-bit decisions in temporary builds."""
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
import kit604ab as kit
import kit604ew
from splice604ez import EDIT, compare, errors, run

ACQ = r"""
        std::fprintf(stderr,"Q %d %a %a %a %a %a %a %a %a %a %a\n",
                     int(flat604),r.acq_time*fs_,r.freq_offset_hz,fo_,rate_,
                     r.data_start_sample,phase_offset_,h_last_.real(),h_last_.imag(),
                     r.acq_metric, double(data_start_sym_));
"""
STATE = r"""
            std::fprintf(stderr,"S %a %a %a %a",wr,tau,h.real(),h.imag());
            for(int j=0;j<NF;++j)
                std::fprintf(stderr," %a %a %a",g[j].real(),g[j].imag(),pw[j]);
            std::fputc('\n',stderr);
"""
WORDS = r"""
        auto bits604=[](const std::vector<int>& bits) {
            unsigned long long x=0;
            for(int j=0;j<40;++j) x=(x<<1)|bits[(j+34)%40];
            return x;
        };
        std::fprintf(stderr,"D %010llx %010llx %010llx\n",
                     bits604(v),bits604(initial604fa),bits604(refined));
"""


def build(dest, guard=False, modify=None):
    replace = kit.replace

    def edit(f,k,v):
        if 'redraw(c.seed, 60410)' in v and not guard:
            replace(f,k,EDIT)
        elif f.name=='appd_walsh.h':
            if guard:
                with patch.object(kit,'replace',replace):
                    kit604ew.guard(f)
            else:
                replace(f,k,v)
            def before(key, extra):
                replace(f,key,extra+key)
            rx=f.with_name('appd_rx.h')
            key='        r.data_start_sample = spos((double)data_start_sym_);'
            replace(rx,key,key+ACQ)
            before('            bool alt = i == nsym - 1;',STATE)
            before('        const bool weak_block = bq < 0.25;',
                   '        std::fprintf(stderr,"B %a %d %d\\n",bq,alt_wins,int(!pending.empty()));\n')
            before('        // Deep fades can leave a valid Short block boundary',
                   '        const auto initial604fa = refined;\n')
            before('        if (weak_block && v != refined) break;',WORDS)
            if modify:
                modify(f,replace)
        else:
            replace(f,k,v)
    with patch.object(kit,'replace',edit):
        kit.build(dest)


def parse(raw):
    data=[]
    for line in raw.decode().splitlines():
        tag,*v=line.split()
        if tag=='Q':
            assert int(v[0])==len(data)
            blocks=[]
            data.append((tuple(map(float.fromhex,v[1:])),blocks))
            states=[]
        elif tag=='S':
            states.append(tuple(map(float.fromhex,v)))
        elif tag=='B':
            assert len(states)==40
            blocks.append([states,float.fromhex(v[0]),int(v[1]),int(v[2]),None])
            states=[]
        elif tag=='D':
            assert len(v)==3
            blocks[-1][-1]=v
        else:
            raise ValueError(tag)
    assert len(data)==2 and not states
    return data


def differences(a,b):
    assert len(a)==len(b)
    return [j for j,(x,y) in enumerate(zip(a,b)) if x!=y]


def analyze(traces):
    for m,(q,blocks) in traces.items():
        print('mask',m,'lock/sample Hz effective rate start phase h metric origin',q)
        for i in (0,2,6):
            s=blocks[i][0][0]
            print('entry',i,'sample',q[4]+q[5]+i*5120*q[3]+s[1],'wr tau h',s[:4])
    for mask in (1,2):
        q,b=traces[mask]
        base,a=traces[3]
        print('mask vs 3',mask,'Q diff',differences(q,base))
        x=[p for w in a for p in w[0]]
        y=[p for w in b for p in w[0]]
        for field,sl in [('wr',slice(0,1)),('tau',slice(1,2)),('h',slice(2,4)),
                         ('g',slice(4,None,3)),('g_im',slice(5,None,3)),('pw',slice(6,None,3))]:
            print(field,next((i for i,(u,v) in enumerate(zip(x,y)) if u[sl]!=v[sl]),None))
        for i in (2,6):
            print('word',i,'state components unequal',len(differences(a[i][0][0],b[i][0][0])),
                  'decision distances',[(int(u,16)^int(v,16)).bit_count()
                   for u,v in zip(a[i][4],b[i][4])])


def report():
    t=[4803416,-5,75,20,.5,6,450,2550,'dual']
    traces={}
    expected={3:((17,24,0,0),(20,24,0,0)),1:((22,24,13,0),(17,24,21,0)),
              2:((17,26,0,10),(20,22,18,22))}
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        build(d/'trace')
        for m in (3,1,2):
            (ref,arms,wave),raw=run(d,d/'trace',t,10*m+1)
            low=raw[:len(wave)]
            data=parse(raw[len(wave):])
            if m==3:
                original=ref,arms,low
            assert (ref,low)==(original[0],original[2])
            assert len(wave)==61953*8 and wave[19072*8:]==low[19072*8:]
            assert wave!=low and (m!=2 or wave[:8832*8]==low[:8832*8])
            for k,a in enumerate(arms):
                assert a[:5]==[1,1,1,360,10]
                e=errors(ref,a)
                delta=compare(a[-1],original[1][k][-1])
                assert (e[2],e[6],delta[2],delta[6])==expected[m][k]
                assert sum(e)==e[2]+e[6] and sum(delta)==delta[2]+delta[6]
                q,blocks=data[k]
                assert len(blocks)==10 and ''.join(b[4][2] for b in blocks)[:90]==a[-1]
                for i in (2,6):
                    truth=int(ref[i*10:i*10+10],16)
                    print(m,k,i,'first/refined/final',[(int(x,16)^truth).bit_count()
                                                       for x in blocks[i][4]])
            traces[m]=data[0]
        analyze(traces)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
