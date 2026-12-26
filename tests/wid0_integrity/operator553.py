# SPDX-License-Identifier: GPL-3.0-or-later
"""Static-path calibration only. Run from repository root with Python 3."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import numpy as np
from scipy.signal import butter, sosfilt, hilbert
from scipy.interpolate import CubicSpline

SRC = Path('third_party/m110-modem/src')
FS = 9600
W = 2*np.pi*1800/FS

def build(tmp):
    source = (SRC/'m110d/appd_rx.h').read_text()
    first = source.index('inline std::vector<double> srrc_taps')
    end = source.index('\n}', source.index('inline std::vector<cplx> to_baseband'))+2
    code = r'''
#include "channel/appe_channel.h"
#include <iostream>
using cplx = std::complex<double>;
constexpr double kCarrierHz=1800, kRolloff=.35;
''' + source[first:end] + r'''
int main(){
    std::vector<double> x(8192);
    if (!std::cin.read((char*)x.data(), x.size()*sizeof(double))) return 1;
    auto y=appe::resample_clock(x,9600,20,0);
    std::cout.write((char*)y.data(),y.size()*sizeof(double));
    auto a=appe::analytic(y);
    for(size_t i=0;i<y.size();++i) y[i]=a[i].real();
    appe::Config cfg;
    cfg.bp_lo_hz=450;
    cfg.bp_hi_hz=2550;
    appe::run_biquads(appe::audio_filter(cfg,9600),y);
    auto z=to_baseband(y,9600,4);
    std::cout.write((char*)z.data(),z.size()*sizeof(cplx));
}
'''
    exe = Path(tmp)/'native'
    subprocess.run(['g++','-std=c++17','-O2','-I',str(SRC),'-x','c++','-','-o',str(exe)],
                   input=code.encode(),check=True)
    return exe

def clock(x):
    t = np.arange(len(x))/1.000020
    i = np.floor(t).astype(int)
    q = (t-i)*1024
    p = np.floor(q)
    taps = np.arange(-15,17)
    def kernel(phase):
        d = taps-phase[:,None]/1024
        return np.sinc(d)*np.i0(9*np.sqrt(np.maximum(0,1-(d/16)**2)))/np.i0(9)
    u = (q-p)[:,None]
    return (np.pad(x,(15,16))[i[:,None]+15+taps] *
            ((1-u)*kernel(p)+u*kernel(p+1))).sum(axis=1)

def run(exe):
    t = np.arange(-32,33)/4
    b = .35
    h = np.full_like(t,1-b+4*b/np.pi)
    v = t[t!=0]
    h[t!=0] = (np.sin(np.pi*(1-b)*v)+4*b*v*np.cos(np.pi*(1+b)*v))/(np.pi*v*(1-(4*b*v)**2))
    h /= np.linalg.norm(h)
    sos = np.vstack([butter(8,f,btype=k,fs=FS,output='sos')
                     for f,k in [(450,'highpass'),(2550,'lowpass')]])
    n = np.arange(8192)
    carrier = np.exp(1j*W*n)
    def base(a):
        return np.convolve(sosfilt(sos,a)*carrier.conj(),h,'same')
    rng = np.random.default_rng(553)
    for kind in ['impulse','word','control']:
        s = np.zeros(len(n))
        if kind=='impulse':
            s[4096] = 1
        else:
            s[1536:6656:4] = rng.choice([-1.,1.],1280)
        x = (np.convolve(s,h,'same')*carrier).real.copy()
        raw = subprocess.check_output([exe],input=x.tobytes())
        c = np.frombuffer(raw,'f8',len(n))
        z = np.frombuffer(raw,'c16',offset=x.nbytes)
        y = clock(x)
        a = hilbert(y,16384)[:len(y)]
        positive = base(a)
        image = base(a.conj())
        full = positive+image
        ce = np.max(abs(c-y))
        be = np.max(abs(full-z))
        print(kind,'clock and baseband max errors',ce,be)
        np.testing.assert_allclose(c,y,atol=1e-7,rtol=0)
        np.testing.assert_allclose(z,full,atol=1e-7,rtol=0)
        cubic = CubicSpline(n,full)
        for frac in [0,.25,.5]:
            i = np.arange(1536,6656,2)
            target = z[i]*(1-frac)+z[i+1]*frac
            def err(test):
                return np.linalg.norm(test-target)/np.linalg.norm(target)
            ref = np.interp(i+frac,n,full)
            noimage = np.interp(i+frac,n,positive)
            e = err(ref),err(noimage),err(cubic(i+frac))
            print(kind,frac,'full, omit image, cubic RX',*(format(x,'.7g') for x in e))
            def fitted(test):
                return err(test*(np.vdot(test,target)/np.vdot(test,test)))
            fit = fitted(noimage),fitted(cubic(i+frac))
            print('after complex gain fit',*map(float,fit))
            assert e[0]<1e-7
            if frac==0:
                assert e[2]<1e-7
            elif kind!='impulse':
                assert e[2]>e[1] and fit[1]>fit[0]

if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        run(build(tmp))
