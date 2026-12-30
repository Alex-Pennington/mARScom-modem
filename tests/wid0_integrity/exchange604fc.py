# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnostic state transfers between two equally acquired synthetic records."""
from unittest.mock import patch
import os
import struct
import trace604fa as tr
from trace604fa import Path, TemporaryDirectory, run, parse, STATE

# The first trial leaves all state alone. Trial 0 explicitly reloads self.
SET = r"""
            if (!i && pos==in.start_sym+2560 && family604>=0) {
                double state[49];
                auto file=std::fopen(std::getenv("BANK604FC"),"rb");
                if (!file || std::fread(state,sizeof(double),49,file)!=49)
                    throw std::runtime_error("state bank unavailable");
                std::fclose(file);
                const int flags=family604 ? family604 : 7;
                if(flags&1) tau=state[1];
                if(flags&2){wr=state[0];h=cplx(state[2],state[3]);}
                if(flags&4) for(int j=0;j<NF;++j){
                    g[j]=cplx(state[4+3*j],state[5+3*j]);
                    pw[j]=state[6+3*j];
                }
            }
"""
LOOP = r"""
            const auto base604=r;
            auto original604=r;
            const int last604=flat604 || !std::getenv("DONOR604FC") ? -1 : 7;
            for(family604=-1;family604<=last604;++family604) {
                r=base604;
                std::fprintf(stderr,"Trial %d\n",family604);
                DECODE604
                if(family604==-1) original604=r;
                std::fprintf(stderr,"Result %d %ld %d\n",r.eom,r.eom_bit,r.blocks_decoded);
            }
            r=original604;
            family604=-1;
"""


def modify(f,replace):
    k='inline void decode_walsh('
    replace(f,k,'inline thread_local int family604=-1;\n'+k)
    replace(f,STATE,SET.replace('std::getenv("BANK604FC")',
            'std::getenv(family604 ? "DONOR604FC" : "SELF604FC")')+STATE)
    rx=f.with_name('appd_rx.h')
    s=rx.read_text()
    start=s.index('            decode_walsh({')
    key=s[start:s.index('\n        } else',start)]
    replace(rx,key,LOOP.replace('DECODE604',key))


def split(raw):
    q,rest=raw.split(b'\n',1)
    assert q.startswith(b'Q 0 ')
    trials,flat=rest.split(b'Q 1 ')
    out={}
    for trial in trials.split(b'Trial ')[1:]:
        i,body=trial.split(b'\n',1)
        body,end=body.split(b'Result ')
        assert end.strip()==b'1 360 10'
        # Use the original parser on a pair of complete receiver traces.
        pair=parse(q+b'\n'+body+b'Q 1 '+flat.split(b'\n',1)[0]+b'\n'+body)
        out[int(i)]=pair[0]
    return out,flat


def collect(d,m,pad,other=None):
    bank=lambda j: str(d/f'{pad}-{j}.bin')
    env={'SELF604FC':bank(m),'PAD604FC':str(pad)}
    if other:
        env['DONOR604FC']=bank(other)
    with patch.dict(os.environ,env):
        if not other:
            os.environ.pop('DONOR604FC',None)
        t=[4803416,-5,75,20,.5,6,450,2550,'dual']
        result,log=run(d,d/'probe',t,10*m+1)
    ref,arms,wave=result
    assert len(wave)==61953*8 and wave[(19072-pad)*8:]==log[(19072-pad)*8:len(wave)]
    trials,flat=split(log[len(wave):])
    q,b=trials[-1]
    assert all(a[:5]==[1,1,1,360,10] for a in arms)
    assert ''.join(row[4][2] for row in b)[:90]==arms[0][5]
    if not other:
        Path(bank(m)).write_bytes(struct.pack('=49d',*b[2][0][0]))
    return result,trials,flat


def distance(a,b):
    return [(int(x,16)^int(y,16)).bit_count() for x,y in zip(a,b)]


def report():
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        edit=tr.EDIT.replace('low.begin()+start(2)','low.begin()+cut').replace(
            'y.begin()+start(2)','y.begin()+cut').replace('std::copy(',
            'long cut=start(2)-std::stoi(std::getenv("PAD604FC")); std::copy(')
        with patch.object(tr,'EDIT',edit):
            tr.build(d/'probe',modify=modify)
        for pad in (0,128):
            saved={m:collect(d,m,pad) for m in (1,3)}
            a,b=[saved[m][0][2] for m in (1,3)]
            assert a[:8832*8]==b[:8832*8] and a[(19072-pad)*8:]==b[(19072-pad)*8:]
            assert saved[1][1][-1][0]==saved[3][1][-1][0]
            if pad==0:
                orig={m:saved[m][0][1] for m in saved}
            assert all(saved[m][0][1]==orig[m] for m in saved)
            for m in (1,3):
                result,trials,flat=collect(d,m,pad,4-m)
                prior,base,check=saved[m]
                assert prior==result and flat==check and trials[-1]==trials[0]==base[-1]
                donor=saved[4-m][1][-1][1][2]
                assert trials[7][1][2][0][0]==donor[0][0]
                for key in range(8):
                    blocks=trials[key][1]
                    assert blocks[:2]==base[-1][1][:2]
                    print(pad,m,key,distance(blocks[2][4],donor[4]),
                          'other changes',[i for i in range(3,10)
                           if blocks[i][4][-1]!=base[-1][1][i][4][-1]],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
