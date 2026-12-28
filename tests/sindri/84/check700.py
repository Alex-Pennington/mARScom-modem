"""Independent FFT and release audit of 700. Inputs stay in scratch."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np
from scipy.signal import firwin


def metrics(x):
    s = np.fft.fft(x[:487016],524288)
    s[1:262144] *= 2
    s[262145:] = 0
    z = np.fft.ifft(s)
    real = weight = 0
    angles = []
    for start in (286520,286920):
        c = [z[k+6]*z[k-6].conjugate() for k in range(start,start+246*800,800)]
        v = sum(c)*np.exp(-.9j*np.pi)
        w = sum(map(abs,c))
        real += v.real
        weight += w
        angles.append(v.imag/w)
    return real/weight,sum(map(abs,angles)),abs(angles[0]-angles[1])


def read(log,skip=0):
    out = {}
    for line in log.read_text().splitlines():
        row = line.split()
        key = tuple(row[skip:skip+2])
        assert key not in out
        out[key] = row[:skip]+row[skip+2:]
    return out


def audit(noise,saved,new,fresh,*roots):
    filt = firwin(257,[300,3300],fs=48000,pass_zero=False)
    changes = read(noise)
    old = read(saved)
    latest = read(new,2)
    assert (len(changes),len(old),len(latest))==(146,156,12)
    assert {k[0] for k in old}.isdisjoint(k[0] for k in latest)
    assert set(latest)=={(seed,arm) for seed in ('7000101','7000102')
                         for arm in ('intact-0','sustained-0','data-0','data-1','probe-0','probe-1')}
    counts = Counter()
    payloads = set()
    for root in (*roots,fresh):
        for path in root.glob('*/*/observe.log'):
            d = path.parent
            key = (d.parent.name,d.name)
            truth = (d/'truth').read_bytes()
            msg = (d/'plain.stream.bin').read_bytes()
            assert len(truth)==300 and msg==(d/'observe.cat').read_bytes()==(d/'plain.cat').read_bytes()
            lines = path.read_text().splitlines()
            blocks = [x for x in lines if x.startswith('  block ')]
            assert blocks and all(' pass=1 ' in x for x in blocks)
            assert [x.split()[1] for x in lines if x.startswith('SEQ645 ')][-1]=='1'
            assert not any(x.startswith('FALLBACK646') for x in lines)
            assert any(' stream_ok=1 ' in x for x in lines)
            if root==fresh:
                assert truth not in payloads and truth==(d.parent/'payload').read_bytes()
                a,b,*row = latest.pop(key)
                errors = 685 if key[0]=='7000101' else 686
                assert (int(a),int(b))==((0,errors) if msg==truth else (errors,0))
                assert (msg!=truth)==(key[1]=='sustained-0')
                if msg!=truth:
                    assert 'FINISH646 2' in lines and len(blocks)==2 and 'last=1 eom=1' in blocks[-1]
                    assert msg!=truth[:len(msg)]
            else:
                payloads.add(truth)
                row = old.pop(key)
            vote,ok,n,exact,r,q,t,u,flag = row
            assert vote==next(x.split()[3] for x in lines if x.startswith('SIGN646 stream '))
            assert ok=='1' and int(n)==len(msg)==(300 if msg==truth else 100)
            assert int(exact)==(msg==truth)
            x = np.frombuffer((d/'audio.wav').read_bytes()[44:],dtype='<i2')
            ar,aq,delta = metrics(x)
            br,bq,other = metrics(np.convolve(x[:500000],filt,'same'))
            np.testing.assert_allclose([ar,aq,br,bq],list(map(float,[r,q,t,u])),atol=5.1e-8,rtol=0)

            def switch(v,w):
                return vote=='4/0' and v>=.3711275 and w<.70

            assert int(flag)==(switch(ar,aq) or switch(br,bq))
            counts['fresh' if root==fresh else 'saved',int(exact),int(flag)] += 1
            if root!=fresh and root!=roots[0]:
                off,good,i,j,k,l,m,h = changes.pop(key)
                assert (off,good)==(vote,exact)
                np.testing.assert_allclose([ar,delta,br,other],list(map(float,[i,j,l,m])),atol=5.1e-7,rtol=0)
                assert int(k)==switch(ar,delta) and int(h)==switch(br,other)
                counts['filter',int(exact),int(k),int(h)] += 1
    assert not changes and not old and not latest
    for k,v in sorted(counts.items()):
        print(*k,v)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(*map(Path,sys.argv[1:]))
