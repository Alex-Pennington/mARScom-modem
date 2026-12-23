# SPDX-License-Identifier: GPL-3.0-or-later
"""Is the top-two decision due to fitting gains on differing symbols?
Use a common fit only where filtered templates match. Freeze top two
from model512, then compare with clean training/evaluation as diagnostics.
"""
from model512 import np,Grid,target,filters,apply,basis,words,modes,estimated,controls

def duel(z,W):
    s=estimated(z,W)
    pair=np.argsort(-s)[:2]
    assert s[pair[0]]>s[pair[1]]
    A=basis(z)
    h=words(z)
    B=np.stack([apply(A*g,W) for g in modes(z)])
    # Exact mean template energy for the same penalty used in model512.
    penalty=2*sum(((h[:-1]@(U.conj()@U.T).real)*h[:-1]).sum(1).mean() for U in B)/z.count
    D=np.stack([h[pair]@U for U in B],axis=-1)
    keep=np.max(abs(D[0]-D[1]),axis=1)<1e-12
    Y=apply(z.y[[1,3]],W)
    def solve(X,y):
        return np.linalg.solve(X.conj().T@X+penalty*np.eye(3),X.conj().T@y)
    def margin(g,y):
        r=y-D@g
        e=(abs(r)**2).sum(1)
        return (e[1]-e[0])/np.vdot(Y[0],Y[0]).real
    fits=[solve(D[0,keep],y[keep]) for y in Y]
    margins=[margin(g,y) for g in fits for y in Y]
    self_cost=[]
    for X in D:
        g=solve(X,Y[0])
        self_cost.append(np.linalg.norm(Y[0]-X@g)**2+penalty*np.linalg.norm(g)**2)
    gap=(self_cost[1]-self_cost[0])/np.vdot(Y[0],Y[0]).real
    assert abs(gap-(s[pair[0]]-s[pair[1]]))<1e-10
    print(z.key,z.errors[pair].tolist(),int(keep.sum()),np.round([gap,*margins],7).tolist(),flush=True)

if __name__=='__main__':
    W=filters()[-1]
    for i in (4,5,6):duel(Grid(target,i),W)
    for z in controls():duel(z,W)
