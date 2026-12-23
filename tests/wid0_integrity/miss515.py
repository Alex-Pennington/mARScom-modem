# SPDX-License-Identifier: GPL-3.0-or-later
"""Post hoc investigation of the two wrong deliveries from agree515.
Freeze all three predictions, then inspect votes even on vetoes.
The known word is used solely for reporting and the clean timing audit."""
from trace515 import np, capture, load, fixture
from compare515 import inputs, offsets, shift, existing, expanded, digits
from cross514 import evaluate, modes, words

first=(5152182,5151006,5153003,-1,6,6)
last=(5152585,5151157,5153008,3,6,7)

def diagnose(t,i):
    z,adj=load(t,i)
    view=inputs(z)
    bank=shift(view)
    ks=offsets(view,adj,bank)
    pairs=[]
    for k in ks:
        A=bank(k)
        idx,_=existing(view,A)
        bits,_=expanded(view,A,k,adj,bank)
        pairs.append((idx,bits))
    same=all(idx==pairs[0][0] and np.array_equal(digits(bits[None])[0],view.d[idx])
             for idx,bits in pairs)
    ref=np.unpackbits(np.frombuffer(bytes.fromhex(fixture(t[0])),dtype=np.uint8)).astype(int)
    truth=np.roll(ref[i*40:i*40+40],-6)
    assert np.array_equal(digits(truth[None])[0],z.d[-1])
    print(t[2],i,'N, nearest, stock',z.N,int(z.errors[:-1].min()),int(z.errors[z.ini]),
          'timings',np.round(ks,5).tolist(),'veto',bool(np.ptp(ks)>1),'agree',same,
          'errors',[(int(z.errors[idx]),int((bits!=truth).sum())) for idx,bits in pairs],flush=True)
    phi=modes(z)
    h=words(z)[-1]
    def residual(k):
        X=(phi*(h@bank(k))).T
        return np.linalg.lstsq(X,z.y[3],rcond=None)[1].item()/z.energy[3]
    opt=min(np.arange(-3,3.01,.125),key=residual)
    print('clean residuals',np.round([residual(k) for k in ks],6).tolist(),
          'best clean advance and audit',float(opt),evaluate(z,bank(opt)),flush=True)

if __name__=='__main__':
    # first was captured by agree515. Generate last once with capture(last).
    for t in (first,last):
        for i in range(t[4],t[5]+1):diagnose(t,i)
