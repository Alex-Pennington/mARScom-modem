# SPDX-License-Identifier: GPL-3.0-or-later
"""Read the private grid510 cache only. Replace one bin's samples with
their noise-free counterparts in training, evaluation, or both. Keep all
candidate rankings, gains and test terms recomputable from prefix sums.
Truth evaluated separately. No receiver feedback."""
from grid510 import Grid,cases,np

def analyze(z):
    tr,ev=z.parts(12)
    delta=z.stats[4]-z.stats[2]
    def at(x):
        return delta[:,np.searchsorted(z.edges,np.clip(x,0,z.count))]
    def terms(train,evaluate):
        g=train/tr[0].real
        return (2*(g.conj()*evaluate).real-abs(g)**2*ev[0].real)/z.energy[1]
    base=terms(tr[2],ev[2])
    rival=int(np.argmax(np.where(z.errors>0,base.sum(1),-np.inf)))
    d=base[rival]-base[-1]
    mask=z.d[rival]!=z.d[-1]
    print(z.key,'different',np.where(mask)[0].tolist(),'net',d[mask].sum(),d[~mask].sum())
    print('largest',[(int(i),float(d[i])) for i in np.argsort(-abs(d))[:5]])
    print('roles: bin, training/evaluation/both best incorrect gap, fixed-rival gap, count ahead')
    total=0
    scores=[]
    for i in range(40):
        def cut(x):return at(np.clip(x,z.lo[i],z.hi[i]))
        increment=cut(z.lo-z.g)-cut(z.lo-12*z.w)+cut(z.hi+12*z.w)-cut(z.hi+z.g)
        total=total+increment
        row=[]
        for fit,score in [(1,0),(0,1),(1,1)]:
            y=ev[2].copy()
            if score:y[:,i]=ev[4,:,i]
            v=terms(tr[2]+fit*increment,y).sum(1)
            gap=v-v[-1]
            row.append([float(gap[z.errors>0].max()),float(gap[rival]),int(np.sum(gap[z.errors>0]>0))])
        scores.append(row)
        print(i,row)
    assert np.max(abs(total-(tr[4]-tr[2])))<1e-9
    scores=np.array(scores)
    for j in range(3):
        print('flips',j,np.flatnonzero(scores[:,j,0]<0).tolist(),'min',scores[:,j,0].argmin(),scores[:,j,0].min())
if __name__=='__main__':
    analyze(Grid(cases[0],6))
