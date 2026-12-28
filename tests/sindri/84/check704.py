"""Audit 704 using independent PCM masks and the actual first block."""
from pathlib import Path
import random
import sys
import numpy as np
from scipy.signal import firwin, fftconvolve
from distance703 import table
from check703 import indices, code


def audit(root,reader):
    taps = firwin(257,[300,3300],pass_zero=False,fs=48000,window='hamming')
    for seed,t in ((7040101,2),(7040102,102)):
        r = root/str(seed)
        truth = random.Random(seed).randbytes(300)
        original = np.frombuffer((r/'src.wav').read_bytes()[44:],dtype='<i2').astype(float)
        mask = np.flatnonzero(list(code(i==t for i in range(720))))
        ix = indices()[mask]
        arms = {'raw0','band0','band4','band5','band6','mute6','raw6'}
        assert {p.name for p in r.iterdir() if p.is_dir()}==arms
        for arm in sorted(arms):
            d = r/arm
            n = int(arm[-1])
            x = original.copy()
            for j in ix[:n].flat:
                k = 254520+j*20
                x[k-10:k+10] *= 0 if arm=='mute6' else -1
            y = np.frombuffer((d/'audio.wav').read_bytes()[44:],dtype='<i2')
            if arm.startswith('raw'):
                assert np.array_equal(y,np.rint(x/2))
            else:
                assert np.max(np.abs(y-fftconvolve(x/2,taps,mode='same')))<.500001
            assert truth==(d/'truth').read_bytes()
            msg = (d/'plain.stream.bin').read_bytes()
            assert len(msg)==300 and msg==(d/'observe.stream.bin').read_bytes()==(d/'observe.cat').read_bytes()
            log = (d/'observe.log').read_text().splitlines()
            assert not any(l.startswith('FALLBACK646') for l in log)
            assert [l.split()[1] for l in log if l.startswith('SEQ645 ')][-1]=='1'
            assert any(' stream_ok=1 ' in l and ' stream_bqmin=40.00 ' in l for l in log)
            blocks = [l for l in log if l.startswith('  block ')]
            assert len(blocks)==4 and all(' pass=1 ' in l for l in blocks)
            assert 'at=15.040 bytes=90 ' in blocks[0] and 'last=1 eom=1' in blocks[-1]
            assert int(next(l.split()[1] for l in log if l.startswith('FINISH646 ')))>0
            errors = [i for i in range(2400) if (truth[i//8]^msg[i//8])>>(i%8)&1]
            values = table(reader.resolve(),d)[t]
            nflip = 0 if arm=='mute6' else n
            assert values[:-2]==[-127]*nflip+[127]*(10-nflip)
            assert values[-2]==127*(10-2*nflip)
            if nflip==5:
                bit = lambda i: (truth[i//8]>>(i%8))&1
                expected = [t,t+3] if bit(t+3) else [t] if bit(t) else []
            else:
                expected = [t] if nflip==6 else []
            assert errors==expected
            print(seed,arm,values[-2:],errors)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(*map(Path,sys.argv[1:]))
