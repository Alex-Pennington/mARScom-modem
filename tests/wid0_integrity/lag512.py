# SPDX-License-Identifier: GPL-3.0-or-later
"""Select delay without labels by per-bin Walsh projections. Audit with
clean reference residual only after selection. Fixed 0.001 loading."""
from response512 import np,Grid,target,filters,basis,estimated,controls,words,modes,shaped

def infer(z,W):
    D=shaped(z)
    f=np.fft.fftfreq(4096,1/4800.)
    spectrum=np.fft.fft(D,4096)
    def project(a):
        v=0.
        for i in range(40):
            l=max(0,z.lo[i]+z.g)
            r=min(z.count,z.hi[i]-z.g)
            if r<=l:continue
            t=a[4*i:4*i+4,l:r]
            v+=np.max(abs(t.conj()@z.y[1,l:r])**2/(abs(t)**2).sum(1))
        return v
    def shifted(k):
        return np.fft.ifft(spectrum*np.exp(2j*np.pi*f*k/9600))[:,:z.count]
    grid=np.arange(-2,2.1,.5)
    k=grid[np.argmax([project(shifted(d)) for d in grid])]
    a=shifted(k)
    s=estimated(z,W,a)
    return k,s,shifted,grid

def compare(z,W):
    k,s,shifted,grid=infer(z,W)
    ref=words(z)[-1]
    def residual(a):
        X=(modes(z)*(ref@a)).T
        return np.linalg.lstsq(X,z.y[3],rcond=None)[1].item()/z.energy[3]
    a=shifted(k)
    clean=np.array([residual(shifted(d)) for d in grid])
    print(z.key,float(k),float(grid[clean.argmin()]),np.round([residual(basis(z)),residual(a),clean.min()],5).tolist(),
          int(z.errors[s.argmax()]),int((s>s[z.errors[:-1]==0].max()).sum()),flush=True)

if __name__=='__main__':
    W=filters()[-1]
    for i in (4,5,6):compare(Grid(target,i),W)
    for z in controls():compare(z,W)
