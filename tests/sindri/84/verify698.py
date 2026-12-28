"""Independent phase and release checks for hold698, using a direct DFT mask."""
from pathlib import Path
import sys
import wave

import numpy as np


def verify(root,log):
    keys = {(str(seed),f'{arm}-{dip}') for seed in (6980201,6980202)
            for arm in ('intact','sustained','data','probe') for dip in (0,1)}
    flips = []
    for row in log.read_text().splitlines():
        seed,name,off,a,b,ok,seq,n,exact,value,flip = row.split()
        keys.remove((seed,name))
        d = root/seed/name
        truth = (d/'truth').read_bytes()
        msg = (d/'plain.stream.bin').read_bytes()
        assert len(truth)==300 and msg==(d/'observe.cat').read_bytes()
        wrong = name.startswith('sustained')
        assert len(msg)==int(n)==(100 if wrong else 300)
        assert all((u!=v)==wrong for u,v in zip(msg,truth))
        mask = bytes(u^v for u,v in zip(msg,truth))
        if wrong:
            assert mask==bytes([255 if seed=="6980201" else 251])+bytes([255])*99
        assert int(exact)==1-wrong and int(a)==(686*wrong if seed=='6980201' else 685*wrong)
        assert int(b)==(686-int(seed=='6980202'))*(not wrong)
        lines = (d/'observe.log').read_text().splitlines()
        assert next(x.split()[3][0] for x in lines if x.startswith('SIGN646 stream '))==off
        assert int(off)==(0 if name.startswith('intact') else 4)
        assert [x.split()[1] for x in lines if x.startswith('SEQ645 ')][-1]==seq==ok=='1'
        assert any(' stream_ok=1 ' in x for x in lines)
        blocks = [x for x in lines if x.startswith('  block ')]
        assert blocks and all(' pass=1 ' in x for x in blocks)
        if wrong:
            assert len(blocks)==2 and ' bytes=90 ' in blocks[0] and ' bytes=10 ' in blocks[1]
            assert next(x.split()[1] for x in lines if x.startswith('FINISH646 '))=='2'
        with wave.open(str(d/'audio.wav'),'rb') as f:
            assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(48000,1,2)
            x = np.frombuffer(f.readframes(482920+4096),dtype='<i2')
        spec = np.fft.fft(x,2**19)
        spec[1:2**18] *= 2
        spec[2**18+1:] = 0
        z = np.fft.ifft(spec)
        j = np.arange(286520,483320,400)
        assert len(j)==492
        u = z[j+6]*z[j-6].conj()
        v = np.average(np.cos(np.angle(u)-.9*np.pi),weights=np.abs(u))
        assert abs(v-float(value))<5.1e-8
        assert int(flip)==(off=='4' and v>=.3711275)
        if int(flip) and not wrong:
            flips.append((seed,name))
        if wrong:
            assert flip=='1'
    assert not keys and len(flips)==4
    print('16 checked, valid reversals',flips)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    verify(*map(Path,sys.argv[1:]))
