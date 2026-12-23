# SPDX-License-Identifier: GPL-3.0-or-later
"""Cross receiver timing in absolute sample coordinates, then check
two receiver-only predictions. Evaluate truth only after selection."""
from timing514 import np,pair,samples,cached
from spectrum513 import rank,modes,words
from response512 import shaped

def shift(z):
    F=np.fft.fft(shaped(z),4096)
    w=2j*np.pi*np.fft.fftfreq(4096,1/4800.)/9600
    return lambda k:np.fft.ifft(F*np.exp(w*k))[:,:z.count]

def project(z,A,y):
    v=0.
    for i in range(40):
        l=max(0,z.lo[i]+z.g)
        r=min(z.count,z.hi[i]-z.g)
        if r<=l:continue
        t=A[4*i:4*i+4,l:r]
        v+=np.max(abs(t.conj()@y[l:r])**2/(abs(t)**2).sum(1))
    return v

def predict(z,n,bank):
    t,y,_=zip(*(samples(n,i) for i in (7,8,9)))
    grid=np.arange(-2,2.1,.5)
    strength=np.array([[project(z,A,v) for v in y] for A in map(bank,grid)])
    k=grid[strength.argmax(0)]
    origin=t-k
    # Symmetric assumes linear propagation. Causal assumes nominal spacing.
    mid=t[1]-(origin[0]+origin[2])/2
    prev=t[1]-(origin[0]+5120)
    print(n,'blind',k.tolist(),'fitted origins',np.round(origin,5).tolist(),
          'relative peak margin',np.round(1-np.sort(strength,axis=0)[-2]/strength.max(0),6).tolist())
    return t[1],dict(blind=k[1],mid=mid,prev=prev)

def evaluate(z,A):
    s,_,p=rank(z,A,lambda a:a)
    X=(modes(z)*(words(z)[-1]@A)).T
    b=X.conj().T@z.y[1]
    g=np.linalg.solve(X.conj().T@X+p*np.eye(3),b)
    ref=np.vdot(b,g).real/z.energy[1]
    exact=z.errors[:-1]==0
    assert np.all(abs(s[exact]-ref)<1e-10)
    ahead=int(((s>ref)&~exact).sum())
    clean=np.linalg.lstsq(X,z.y[3],rcond=None)[1].item()/z.energy[3]
    return [round(float(clean),6),ahead,int(z.errors[s.argmax()]),round(float(s.max()-ref),7)]

def main():
    zz=[cached(n) for n in pair]
    bank=shift(zz[0])
    assert np.array_equal(bank(0),shift(zz[1])(0))
    est=[predict(z,n,bank) for z,n in zip(zz,pair)]
    for j,z in enumerate(zz):
        t,k=est[j]
        other,k2=est[1-j]
        k['cross']=k2['blind']+(t-other)
        assert k['blind']==(1.,-2.)[j]
        for key,d in k.items():
            print(pair[j],key,round(float(d),6),evaluate(z,bank(d)),flush=True)
        # Profile only the known word against the clean signal after the test.
        H=np.fft.fft(words(z)[-1]@shaped(z),4096)
        w=2j*np.pi*np.fft.fftfreq(4096,1/4800.)/9600
        phi=modes(z)
        def clean(d):
            X=(phi*np.fft.ifft(H*np.exp(w*d))[:z.count]).T
            return np.linalg.lstsq(X,z.y[3],rcond=None)[1].item()/z.energy[3]
        opt=min(np.arange(-3,3.01,1/32),key=clean)
        print(pair[j],'oracle',float(opt),float(t-opt),evaluate(z,bank(opt)),flush=True)

if __name__=='__main__':main()
