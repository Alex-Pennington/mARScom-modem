"""Verify the complementary masks, first-block equality and pre-quantization score."""
import random
from pathlib import Path
import subprocess
import sys
import numpy as np
from scipy.signal import fftconvolve, firwin
from check703 import code, indices, rotations


def audit(root,reader):
    ix = indices()
    fir = firwin(257,[300,3300],fs=48000,pass_zero=False,window='hamming')
    for seed,t in ((7050101,2),(7050102,102)):
        r = root/str(seed)
        support = np.flatnonzero(list(code(i==t for i in range(720))))
        assert len(support)==10
        for width in (0,20,32):
            ds = [r/str(i)/str(width) for i in range(2)]
            events = subprocess.check_output([reader.resolve(),*ds],text=True).split()
            assert len(events)==8
            assert int(events[7])==(0 if width else 10)
            assert int(events[6])==({0:40,20:0,32:6 if t==2 else 4}[width])
            values = []
            for i,d in enumerate(ds):
                truth = bytearray(random.Random(seed).randbytes(300))
                truth[t//8] ^= i<<(t%8)
                assert truth==(d/'truth').read_bytes()==(d.parent/'payload').read_bytes()
                x = np.frombuffer((d.parent/'src.wav').read_bytes()[44:],dtype='<i2').astype(float)
                for j in ix[support[6:] if i else support[:6]].flat:
                    center = 254520+20*j
                    x[center-width//2:center+width//2] *= -1
                y = np.frombuffer((d/'audio.wav').read_bytes()[44:],dtype='<i2')
                assert np.max(np.abs(y-fftconvolve(x/2,fir,mode='same')))<.500001
                data = (d/'plain.stream.bin').read_bytes()
                assert len(data)==300 and data==(d/'observe.cat').read_bytes()==(d/'observe.stream.bin').read_bytes()
                errors = [j for j in range(2400) if (data[j//8]^truth[j//8])>>(j%8)&1]
                assert errors==([t] if width and not i else [])
                lines = (d/'observe.log').read_text().splitlines()
                assert any(' stream_ok=1 ' in l for l in lines)
                assert not any(l.startswith('FALLBACK646') for l in lines)
                assert [l.split()[1] for l in lines if l.startswith('SEQ645 ')][-1]=='1'
                blocks = [l for l in lines if l.startswith('  block ')]
                assert len(blocks)==4 and all(' pass=1 ' in l for l in blocks)
                assert 'at=15.040 bytes=90 ' in blocks[0] and 'last=1 eom=1' in blocks[-1]
                assert int(next(l.split()[1] for l in lines if l.startswith('FINISH646 ')))>0
                z = np.fromfile(d/'eq.stream',dtype='<c8')
                a = (z*rotations()[np.arange(len(z))%160]).real[ix[:1372]]
                b = np.unpackbits(np.frombuffer(data,dtype=np.uint8),bitorder='little')[:686]
                u = a*(1-2*np.array(list(code(b))))[:,None]
                bad = u.mean(axis=1)<0
                ratio = -u[bad].mean()/u[~bad].mean() if bad.any() else 0
                k,v,flag = events[3*i:3*i+3]
                assert int(k)==bad.sum()==(4 if width else 0)
                assert abs(float(v)-ratio)<1e-6 and int(flag)==(ratio>.85)
                values.append(data)
            assert (values[0]==values[1])==bool(width)
            print(seed,width,*events)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(*map(Path,sys.argv[1:]))
