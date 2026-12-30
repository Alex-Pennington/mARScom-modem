# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare native, swapped-power and donor path selections on a common suffix."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from transfer604ff import e, split, CASES
from masks604fe import bank, sets, modify as masks_modify
from exposure604fe import changes

EDIT = e.tr.EDIT.replace('start(2),low.end(),y.begin()+start(2)',
                         'start(2)-128,low.end(),y.begin()+start(2)-128')
POWER = r"""
            if (family604==8 && pos==in.start_sym+2560) {
                auto file=std::fopen(std::getenv("POWER604FI"),"rb");
                if(!file || std::fread(pw.data(),sizeof(double),NF,file)!=NF)
                    throw std::runtime_error("power bank unavailable");
                std::fclose(file);
            }
"""
PAYLOAD = r"""
                std::fprintf(stderr,"Bytes %d ",family604);
                for (auto x:r.bytes) std::fprintf(stderr,"%02x",x);
                std::fputc('\n',stderr);
"""


def modify(f,replace):
    loop=e.LOOP.replace('? -1 : 7','? -1 : std::atoi(std::getenv("LAST604FI"))')
    loop=loop.replace('r=base604;', 'if(last604==8 && family604>0 && family604<8) continue; r=base604;')
    with patch.object(e,'LOOP',loop.replace('if(family604==-1)',PAYLOAD+'if(family604==-1)')):
        masks_modify(f,replace)
    replace(f,'transfer604=(family604>=0','transfer604=(family604!=8 && family604>=0')
    replace(f,'            unsigned char bank604[80][15]={};',POWER+'''
            unsigned char bank604[80][15]={}, base604fi[80][15]={};
            if(transfer604){
                auto file=std::fopen(std::getenv("SELF604FC"),"rb");
                if(!file || std::fread(base604fi,1,sizeof(base604fi),file)!=sizeof(base604fi))
                    throw std::runtime_error("base bank unavailable");
                std::fclose(file);
            }''')
    key='                return pw[o]>fing_min;'
    replace(f,key,'''                if(transfer604) return base604fi[2*i+(use==4)][o]!=0;
'''+key)


def parse(raw):
    payload={}
    lines=[]
    for line in raw.splitlines(keepends=True):
        if line.startswith(b'Q 1 '):
            flat=True
        if line.startswith(b'Q 0 '):
            flat=False
        if line.startswith(b'Bytes '):
            _,k,data=line.rstrip(b'\n').split(b' ')
            if not flat:
                assert int(k) not in payload
                payload[int(k)]=data.decode()
        else:
            lines.append(line)
    trials,flat=split(b''.join(lines))
    assert set(payload)==set(trials)
    for k,((q,b),stop) in trials.items():
        n=stop[1] if stop[0] else 40*stop[2]
        assert n==len(payload[k])*4
        assert ''.join(w[4][-1] for w in b[:stop[2]])[:n//4]==payload[k]
    return trials,flat,payload


def run(d,t,order,m,last=-1,allow_donor=False):
    with patch.dict(os.environ,{'POWER604FI':str(d/'power.bin'),'LAST604FI':str(last),'SELF604FC':str(d/'base.bin'),
                                'DONOR604FC':str(d/'target.bin')}):
        result,log=e.run(d,d/'probe',t,10*m+order)
    ref,arms,wave=result
    low=log[:len(wave)]
    assert wave[18944*8:]==low[18944*8:] and wave!=low
    trials,flat,payload=parse(log[len(wave):])
    assert payload[-1]==arms[0][-1]==ref and trials[-1][1]==[1,len(ref)*4,arms[0][4]]
    if last>=0 and not allow_donor:
        assert trials[0]==trials[-1]
    return result,low,flat,trials,payload


def write(d,name,rows):
    raw=bank(rows)
    assert len(raw)==1200
    (d/name).write_bytes(raw)


def check(d,case):
    order,label,seed,sign=case
    lo,hi=(300,2700) if label=='WWW' else (450,2550)
    t=[seed,-5,75*sign,20*sign,.5,6,lo,hi,'dual']
    saved={m:run(d,t,order,m) for m in (1,3)}
    a,b=saved.values()
    assert a[0][0]==b[0][0] and a[1]==b[1] and a[0][2][:8832*8]==b[0][2][:8832*8]
    assert a[3][-1][0][0]==b[3][-1][0][0]
    for m,src in saved.items():
        (q,own),end=src[3][-1]
        donor=saved[4-m][3][-1][0][1]
        native,other=sets(own),sets(donor)
        write(d,'base.bin',native)
        powers=donor[2][0][0][6::3]
        (d/'power.bin').write_bytes(e.struct.pack('=15d',*powers))
        ref=src[0][0]
        def test(last):
            obs=run(d,t,order,m,last)
            assert obs[:3]==src[:3] and obs[3][-1]==src[3][-1]
            for k,((lock,rows),stop) in obs[3].items():
                assert lock==q and rows[:2]==own[:2] and stop==end
                assert obs[4][k][:20]==ref[:20] and obs[4][k][30:]==ref[30:]
            return obs[3],obs[4]
        trials,payload=test(8)
        swapped=trials[8][0][1]
        assert swapped[2][0][0][6::3]==powers
        target=sets(swapped)
        print(seed,m,'native to power',changes(native,target),
              'donor to power',changes(other,target),flush=True)
        def errors(x):
            return (int(x,16)^int(ref,16)).bit_count()
        assert errors(payload[8])==(25 if seed==4805682 and m==1 else 0)
        for arm,base,goal in [('donor',native,other),('power',native,target),
                              ('difference',other,target)]:
            write(d,'base.bin',base)
            write(d,'target.bin',goal)
            if arm=='difference':
                obs=run(d,t,order,m,7,allow_donor=True)
                assert obs[:3]==src[:3] and obs[3][-1]==src[3][-1]
                tr,out=obs[3],obs[4]
                assert out[0]==prior
                assert all(z[1]==end and z[0][1][:2]==own[:2] for z in tr.values())
            else:
                tr,out=test(7)
            if arm=='donor':
                prior=out[7]
                assert errors(prior)==({1:16,3:3}[m] if seed==4805682 else 0)
            else:
                assert out[7]==payload[8] and tr[7][0][1][2][4]==swapped[2][4]
            if seed==4902120:
                assert all(x==ref for x in out.values())
            print(arm,'errors',[errors(out[k]) for k in range(8)],'same stages',
                  [k for k in range(8) if tr[k][0][1][2][4]==swapped[2][4]],flush=True)


def report():
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        with patch.object(e.tr,'EDIT',EDIT):
            e.tr.build(d/'probe',modify=modify)
        for i in (0,3):
            check(d,CASES[i])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
