# SPDX-License-Identifier: GPL-3.0-or-later
"""Estimate gain from the component common to the four Walsh words.
Use noisy guard interiors only. Compare to clean truth gain separately."""
from cross514 import pair,np,samples,cached,shift,predict,words,modes

def common(z,A,y):
    # Mean template projects the chips shared by all dibits.
    out=[]
    for i in range(40):
        l,r=max(0,z.lo[i]+z.g),min(z.count,z.hi[i]-z.g)
        v=A[4*i:4*i+4,l:r].mean(0)
        out.append(np.vdot(v,y[l:r])/np.vdot(v,v))
    return np.array(out)

def smooth(z,x):
    t=(np.arange(len(x))+.5-40)*32/2400.
    u=(np.arange(z.count)+z.skip)/4800.
    # Allow for carrier residual in addition to Gaussian Doppler.
    def K(v):return np.exp(-2*(np.pi*.5*(v[:,None]-t))**2)
    return K(u)@np.linalg.solve(K(t)+np.eye(len(t)),x)

def score(z,A,y):
    h=words(z)
    G=(A.conj()@A.T).real
    return ((2*(A.conj()@y).real-h@G)*h).sum(1)/np.vdot(y,y).real

def trial(z,n):
    bank=shift(z)
    t,est=predict(z,n,bank)
    x=[]
    for i in (7,8,9):
        ti,v,_=samples(n,i)
        d=ti-(t-est['mid']+(i-8)*5120)
        x.extend(common(z,bank(d),v))
    A=bank(est['mid'])
    g=smooth(z,np.array(x))
    # Offline reference only. Never used by smooth.
    X=(modes(z)*(words(z)[-1]@A)).T
    ref=np.linalg.lstsq(X,z.y[3],rcond=None)[0]@modes(z)
    for label,a in [('common',g),('oracle',ref)]:
        s=score(z,A*a,z.y[1])
        best=s[:-1].argmax()
        print(n,label,'gain NMSE, ahead, winner errors, lead over reference',
              round(float(np.linalg.norm(a-ref)**2/np.linalg.norm(ref)**2),5),
              int(((s[:-1]>s[-1]+1e-10)&(z.errors[:-1]>0)).sum()),int(z.errors[best]),
              round(float(s[best]-s[-1]),7),flush=True)
    return A,g,ref

if __name__=='__main__':
    for n in pair:trial(cached(n),n)
