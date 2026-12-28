"""Recompute join orientation using scalar half-frame groups and audit release risk."""
from pathlib import Path
import sys

import numpy as np


def check(d,row):
    truth = (d/'truth').read_bytes()
    msg = (d/'plain.stream.bin').read_bytes()
    lines = (d/'observe.log').read_text().splitlines()
    off,ok,seq,n,exact,r,q,switch = row
    assert len(msg)==int(n)==(300 if int(exact) else 100)
    assert msg==(d/'observe.cat').read_bytes()
    assert (msg==truth)==bool(int(exact)) and len(truth)==300
    assert all(' pass=1 ' in x for x in lines if x.startswith('  block '))
    assert next(x.split()[3] for x in lines if x.startswith('SIGN646 stream '))==off
    assert any(' stream_ok=1 ' in x for x in lines)
    assert [x.split()[1] for x in lines if x.startswith('SEQ645 ')][-1]==seq==ok=='1'
    x = np.frombuffer((d/'audio.wav').read_bytes()[44:],dtype='<i2')
    s = np.fft.fft(x[:487016],2**19)
    s[1:2**18] *= 2
    s[2**18+1:] = 0
    z = np.fft.ifft(s)
    sums,weights = [],[]
    for start in (286520,286920):
        c = [z[k-6].conjugate()*z[k+6] for k in range(start,start+246*800,800)]
        sums.append(sum(c)*np.exp(-.9j*np.pi))
        weights.append(sum(map(abs,c)))
    real = sum(sums).real/sum(weights)
    angles = [v.imag/w for v,w in zip(sums,weights)]
    contrast = abs(angles[0]-angles[1])
    assert abs(real-float(r))<5.1e-8 and abs(contrast-float(q))<5.1e-8
    predict = off=='4/0' and real>=.3711275 and contrast<.70
    assert predict==bool(int(switch))
    # Alternative to cancellation, treat either sense symmetrically.
    alt = off=='4/0' and real>=.3711275 and sum(map(abs,angles))<.70
    return [int(not int(exact)), int(predict and int(exact)), int(not predict and not int(exact)),
            int(alt and int(exact)), int(not alt and not int(exact))]


def audit(old,new,fresh,*roots):
    for log,ds in ((old,roots),(new,[fresh])):
        keys = {(p.parent.parent.name,p.parent.name):p.parent for root in ds
                for p in root.glob('*/*/observe.log')}
        assert len(keys)==(144 if log==old else 12)
        scores = []
        for line in log.read_text().splitlines():
            tokens = line.split()
            if log==new:
                a,b = map(int,tokens[:2])
                tokens = tokens[2:]
                assert (a,b)==((0,685) if tokens[6]=='1' else (685,0))
            d = keys.pop(tuple(tokens[:2]))
            scores.append(check(d,tokens[2:]))
        assert not keys
        print(len(scores),np.sum(scores,axis=0))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(*map(Path,sys.argv[1:]))
