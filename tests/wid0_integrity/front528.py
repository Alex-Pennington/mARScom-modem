# SPDX-License-Identifier: GPL-3.0-or-later
"""Falsify the simple front-end whitening hypothesis. Synthetic offline only.
Compare flat and lead-derived weighting on the same saved audio. The known
simulator filter is a diagnostic comparator, never an inferred parameter."""
from tempfile import TemporaryDirectory
import sys
from scipy.signal import welch, butter, sosfilt
from blind528 import baseline, run, Path, os, np, unpack


def lead(x):
    freq, psd = welch(x[256:1536],fs=9600,nperseg=256,noverlap=128,detrend=False)
    return np.interp(np.fft.rfftfreq(len(x),1/9600),freq,psd)


def known(n):
    cascade = np.vstack([butter(8,edge,typ,fs=9600,output='sos')
                         for edge,typ in [(450,'highpass'),(2550,'lowpass')]])
    return abs(np.fft.rfft(sosfilt(cascade,np.r_[1.,np.zeros(n-1)])))**2


def weight(x, psd):
    w = np.sqrt(1.001/(psd/psd.max()+.001))
    return np.fft.irfft(np.fft.rfft(x)*w,n=len(x))


def check(channel, seed, noise, prefix='', mode='single'):
    os.environ.update(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0')
    t = [channel,-3,75,20,1,0,450,2550,mode,'0']
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/'input'
        sha, (_, ref, [base]), _ = run(t,1,path,exe=baseline/'probe')
        assert sha.startswith(prefix)
        print('case',channel,seed,noise,mode,sha[:16],flush=True)
        x = np.fromfile(path,dtype=np.float64)
        np.testing.assert_allclose(weight(x,np.ones(len(x)//2+1)), x, rtol=0,atol=1e-11)
        outputs = {'stock':base}
        for name, power in [('known',known(len(x))), ('lead',lead(x))]:
            y = weight(x,power)
            assert np.isfinite(y).all() and len(x)==len(y)
            y.tofile(path)
            _, (_, label, [output]), _ = run(t,1,path,True,baseline/'probe')
            outputs[name] = output
        assert label == ref
        for name, output in outputs.items():
            result = 'missing' if not output[2] else 'wrong endpoint'
            if mode!='null' and all(output[:3]) and output[3]==4*len(ref) and len(output[-1])==len(ref):
                diff = unpack(output[-1])^unpack(ref)
                result = [int(diff[j:j+40].sum()) for j in range(0,len(diff),40)]
            print(seed,name,output[:6],result,flush=True)


def fresh():
    import fade528
    from unittest.mock import patch
    source = fade528.source.replace('5281001','5282001').replace('5281128','5282128')
    with patch.object(fade528,'source',source):
        channels = fade528.choose()[:2]
    for j, ch in enumerate([5281052,5270801,*channels]):
        check(ch,5282201+j,5282301+j)
    check(5282401,5282205,5282305,mode='dual')
    check(5282402,5282206,5282402,mode='null')


if __name__=='__main__' and sys.argv[1:]==['fresh']:
    fresh()
elif __name__=='__main__':
    assert sys.argv[1:]==['check']
    check(5281052,5281203,5281303,'0c78d47e8080f43b')
    check(5270801,5280102,5271003,'34d8a22c4c6c47d7')
    check(5281017,5281204,5281304,'f62328a105dcf8ca')
    check(5270801,5271204,5271304,'50531eaabec487b5')
