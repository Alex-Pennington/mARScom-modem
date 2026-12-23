# SPDX-License-Identifier: GPL-3.0-or-later
"""Approximate fixed simulated passband in the candidate templates.
Remove carrier phase and center group delay already absorbed by lock.
Keep all candidates and the same estimated gain model. Offline only.
"""
from model512 import np,Grid,target,filters,basis,estimated,controls,words,apply,modes

def response(f):
    w=2*np.pi*(1725.+f)/9600
    z=np.exp(-1j*w)
    h=np.ones_like(z)
    for fc,hp in [(300,True),(2700,False)]:
        wc=2*np.pi*fc/9600
        c=np.cos(wc)
        for k in range(4):
            alpha=np.sin(wc)*np.cos(np.pi*(2*k+1)/16)
            num=(1+c)*(1-z)**2 if hp else (1-c)*(1+z)**2
            h*=.5*num/(1+alpha-2*c*z+(1-alpha)*z*z)
    return h

def shaped(z):
    f=np.fft.fftfreq(4096,1/4800.)
    delay=-np.angle(response(.5)/response(-.5))/(2*np.pi)
    H=response(f)/response(0.)*np.exp(2j*np.pi*f*delay)
    H[f+1725<=0]=0
    a=basis(z)
    return np.fft.ifft(np.fft.fft(a,4096)*H)[:,:z.count]

def compare(z,F):
    A=shaped(z)
    # Diagnostics only. Measure noiseless fractional error on true path.
    def residual(a):
        D=(modes(z)*(words(z)[-1]@a)).T
        return np.linalg.lstsq(D,z.y[3],rcond=None)[1].item()/z.energy[3]
    out=[]
    for W in F:
        s=estimated(z,W,A)
        out.append([int(z.errors[s.argmax()]),int((s>s[z.errors[:-1]==0].max()).sum())])
    print(z.key,np.round([residual(basis(z)),residual(A)],5).tolist(),out,flush=True)

if __name__=='__main__':
    F=filters()
    for i in (4,5,6):compare(Grid(target,i),F)
    for z in controls():compare(z,F)
