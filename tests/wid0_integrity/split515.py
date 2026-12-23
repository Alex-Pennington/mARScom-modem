# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate removed evaluation terms from gain refitting on 5153008.
Compare a different additive draw on the same payload and fade.
Hold the leading pair fixed during each intervention."""
from compare515 import inputs, shift, offsets, rank, expanded, digits, np
from miss515 import load, last, modes, words, fixture
from influence515 import deletion

def audit(t):
    z,adj=load(t,7)
    view=inputs(z)
    ref=np.unpackbits(np.frombuffer(bytes.fromhex(fixture(t[0])),dtype=np.uint8)).astype(int)
    truth=np.roll(ref[280:320],-6)
    assert np.array_equal(digits(truth[None])[0],z.d[-1])
    _,_,gaps=deletion(view,adj)
    print('minimum refitted gap',round(float(gaps.min()),8),'reversals',int((gaps<=0).sum()))
    bank=shift(view)
    y=view.y[1]
    energy=np.vdot(y,y).real
    for k in offsets(view,adj,bank)[1:]:
        A=bank(k)
        s,g,p=rank(view,A,lambda x:x)
        bits,_=expanded(view,A,k,adj,bank)
        own=s.argmax()
        print(t[2],round(float(k),5),int(z.errors[own]),
              'common errors',int((bits!=truth).sum()),
              'common agrees',np.array_equal(digits(bits[None])[0],view.d[own]))
        exact=np.flatnonzero(z.errors[:-1]==0).item()
        rival=np.argmax(np.where(z.errors[:-1]>0,s,-np.inf))
        ix=[exact,rival]
        X=(words(view)[ix]@A)[:,:,None]*modes(z).T
        keep=(np.arange(view.count)<z.lo[19])|(np.arange(view.count)>=z.hi[19])
        D=X[:,keep,:]
        H=D.conj().transpose(0,2,1)
        refit=np.linalg.solve(H@D+p*np.eye(3),(H@y[keep])[...,None])[...,0]
        def gap(mask,gains):
            pred=(X@gains[:,:,None])[:,:,0]
            e=(abs(y-pred)**2)[:,mask].sum(1)+p*(abs(gains)**2).sum(1)
            return (e[0]-e[1])/energy
        full=gap(slice(None),g[ix])
        assert abs(full-(s[rival]-s[exact]))<1e-10
        fixed=gap(keep,g[ix])
        after=gap(keep,refit)
        print('rival errors, full, without 19 frozen, refit, refit-only change',
              int(z.errors[rival]),np.round([full,fixed,after,after-fixed],8).tolist(),flush=True)

if __name__=='__main__':
    audit(last)
    audit((5152585,5151157,5156006,3,6,7))
