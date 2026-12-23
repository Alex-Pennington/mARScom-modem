# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline reference rank at fixed lists and penalties on 5138004.
The injected word never enters selection or the penalty estimate."""
from bypass513 import Grid,os,np
from cross513 import templates,words,modes,apply,fit,original,grid,first
from spectrum513 import rank

def check(z,k,transform):
    A = templates(z,k)
    s,_,penalty = rank(z,A,transform)
    ref = words(z)[-1]@A
    X = transform(ref*modes(z)).T
    y = transform(z.y[1])
    b = X.conj().T@y
    g = np.linalg.solve(X.conj().T@X+penalty*np.eye(3),b)
    v = np.vdot(b,g).real/np.vdot(y,y).real
    return [int((s>v).sum()),int(z.errors[s.argmax()]),round(float(s.max()-v),8)]

if __name__=='__main__':
    W = fit(original(grid(first))[:8])
    os.chdir('bypass513')
    z = Grid((5136108,5135113,5138004,3),8)
    assert z.errors[:-1].min()==5
    for k in (-2.,-1.5,1.):
        print(k,check(z,k,lambda a:a),check(z,k,lambda a:apply(a,W)),flush=True)
