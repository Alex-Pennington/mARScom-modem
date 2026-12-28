"""Audit stream evidence and test a timing-sensitive coherent alternative."""
import math
import sys
import wave
from array import array
from pathlib import Path

import numpy as np
from scipy.signal import hilbert


def real_score(x,lag):
    values = []
    for off in range(-10,11):
        left = range(254520+32000+off-(lag+1)//2,254520+228800+off-(lag+1)//2,400)
        assert len(left)==492
        values.append(sum(x[i]*x[i+lag] for i in left) /
                      math.sqrt(sum(x[i]**2 for i in left)*sum(x[i+lag]**2 for i in left)))
    return min(values) if lag==1 else max(values)


def coherent(x):
    # Retrospective only, using generator coordinates and guard samples.
    j = 254520+np.arange(80,572)*400
    z = hilbert(np.asarray(x[:j[-1]+4096],dtype=float),N=524288)
    phase = np.exp(-2j*np.pi*1800*12/48000)
    for delta in range(-5,6):
        cross = np.conj(z[j-6+delta])*z[j+6+delta]*phase
        yield cross.real.sum()/np.abs(cross).sum()


def audit(root,log):
    keys = {(str(seed),f'{arm}-{width}-{dip}')
            for seed in (6980101,6980102)
            for arm in ('intact','sustained','data','probe')
            for width in ((0,) if arm=='intact' else (0,20)) for dip in (0,1)}
    rows = {False:[],True:[]}
    for line in log.read_text().splitlines():
        seed,name,off,a,b,ok,seq,n,exact,lag1,lag12 = line.split()
        keys.remove((seed,name))
        d = root/seed/name
        truth = (d/'truth').read_bytes()
        msg = (d/'plain.stream.bin').read_bytes()
        wrong = name.startswith('sustained')
        assert len(truth)==300 and msg==(d/'observe.cat').read_bytes()
        assert len(msg)==int(n)==(100 if wrong else 300)
        assert all((u^v)==255*wrong for u,v in zip(msg,truth))
        assert int(exact)==1-wrong and int(a)==686*wrong and int(b)==686*(not wrong)
        lines = (d/'observe.log').read_text().splitlines()
        assert [x.split()[1] for x in lines if x.startswith('SEQ645 ')][-1]==seq==ok=='1'
        assert any(' stream_ok=1 ' in x for x in lines)
        assert next(x.split()[3][0] for x in lines if x.startswith('SIGN646 stream '))==off
        assert int(off)==(0 if name.startswith('intact') else 4)
        blocks = [x for x in lines if x.startswith('  block ')]
        assert blocks and all(' pass=1 ' in x for x in blocks)
        if wrong:
            assert len(blocks)==2 and ' bytes=90 ' in blocks[0] and ' bytes=10 ' in blocks[1]
            assert next(x.split()[1] for x in lines if x.startswith('FINISH646 '))=='2'
        with wave.open(str(d/'audio.wav'),'rb') as f:
            assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(48000,2,1)
            x = array('h',f.readframes(f.getnframes()))
        for lag,val in ((1,lag1),(12,lag12)):
            assert abs(real_score(x,lag)-float(val))<5.1e-8
        if off=='4':
            rows[wrong].append([float(lag1),float(lag12),*coherent(x)])
    assert not keys
    for wrong,g in rows.items():
        print('wrong',wrong,len(g))
        for col,values in zip(['lag1','lag12',*range(-5,6)],zip(*g)):
            print(col,round(min(values),6),round(max(values),6))


if __name__=='__main__':
    if not __debug__ or sys.byteorder!='little':
        raise RuntimeError('enable assertions on little endian')
    audit(*map(Path,sys.argv[1:]))
