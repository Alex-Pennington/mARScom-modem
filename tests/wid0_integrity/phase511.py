# SPDX-License-Identifier: GPL-3.0-or-later
"""Use existing private grid510 cache. No candidate decisions in timing.
Require both halves of the Walsh bins to choose the late grid for the
late-only repair hypothesis. Test whether clean training or evaluation
alone restores center ranking. Never use clean samples for selection."""
from grid510 import Grid,np,Path

def phase(z):
    # Keep the center of each Walsh interval, avoiding neighboring pulses.
    score=np.zeros((40,3))
    for i,(sl,bank) in enumerate(z.bank):
        lo=max(0,z.lo[i]+z.g)
        hi=min(z.count,z.hi[i]-z.g)
        if hi<=lo:continue
        assert sl.start<=lo<hi<=sl.stop
        a=bank[:,lo-sl.start:hi-sl.start]
        y=z.y[:3,lo:hi]
        score[i]=(abs(y@a.conj().T)**2/(abs(a)**2).sum(1)).max(1)
    return [score[j::2].sum(0)/z.energy[:3] for j in (0,1)]

def report(t):
    z=Grid(t,t[-1])
    v=phase(z)
    j,k=[int(a.argmax()) for a in v]
    print(t,'phase',j,k,'stock',int(z.errors[z.ini]),'r4',
          [z.summary(z.scores(4,m,m))[1] for m in range(3)],flush=True)
    if t==(5107032,5106103,5113003,8,4):
        print('fractions',np.round(v,6).tolist())
        for r in (4,12):
            print(r,'observed,clean-train,clean-test,clean-both',
                  [z.summary(z.scores(r,a,b)) for a,b in [(1,1),(3,1),(1,3),(3,3)]],flush=True)

if __name__=='__main__':
    for p in sorted(Path('grid510/private').iterdir()):
        i,f,n,s,r=map(int,p.name.split('-',4))
        report((s,f,n,r,i))
