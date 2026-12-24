# SPDX-License-Identifier: GPL-3.0-or-later
"""Estimate timing from surrounding received blocks before scoring any labels.
Keep all marker and delivery decisions untouched."""
import numpy as np
from verify529 import metrics
from map529 import read, grid, word, root, unpack
from bypass529 import dest
from audit525 import matrix


def ranking(z,body):
    states = (int(body) & ((1<<34)-1)) | (np.arange(64)<<34)
    X = np.stack([matrix(z,w) for w in states])
    time = np.arange(X.shape[1])+z.start
    y = z.y.T
    loss = np.zeros((64,3))
    for j in range(40):
        left,right = 64*j,64*(j+1)
        test = (time>=left)&(time<right)
        train = (time>=left-128)&(time<right+128)&((time<left-z.guard)|(time>=right+z.guard))
        a = X[:,train]
        h = a.conj().transpose(0,2,1)
        coef = np.linalg.solve(h@a,h@y[train])
        loss += (abs(y[test]-X[:,test]@coef)**2).sum(1)
    values = -loss/(abs(y)**2).sum(0)
    for k in set(values.argmax(0)):
        np.testing.assert_allclose(values[k],metrics(z,states[k])[3:],atol=1e-10,rtol=0)
    return states, values


def trial(seed,i,source):
    sha,[stock],traces = read(seed)
    trace = traces['stock']
    others = []
    for j in [i-1,i+1]:
        if j<0 or j>=stock[4]:
            return
        bits = trace[:,40*j:40*(j+1)]
        z = grid(seed,'stock',j)
        v = metrics(z,word(bits[2])).reshape(2,3)
        others.append(v)
        print(seed,i,'neighbor',j,'agrees',bool((bits==bits[2]).all()),
              'fit,predict',np.round(1000*(v-v[:,1:2]),3).tolist())
    clocks = np.sum(others,axis=0).argmax(1)
    if source=='bypass':
        assert (dest/f'{seed}.ok').read_text()==sha
        base = int(np.fromfile(dest/f'{seed}.{i}',count=4)[2])
    elif source=='wide':
        base = int(np.fromfile(root/str(seed)/f'bank.wide.{i}',count=4)[2])
    else:
        base = word(trace[2,40*i:40*(i+1)])
    states,values = ranking(grid(seed,'stock',i),base)
    winners = states[values.argmax(0)]
    bits = unpack((root/str(seed)/'reference').read_text())[40*i:40*(i+1)]
    assert len(bits)==40
    ref = word(bits)
    errors = [int(w^ref).bit_count() for w in winners]
    ranks = (1+(values>values[ref>>34]+1e-10).sum(0)).tolist() if ref in states else None
    print(seed,i,source,'neighbor timing',clocks-1,'errors',errors,'ranks',ranks,
          'selected errors',[errors[c] for c in clocks],flush=True)


if __name__=='__main__':
    for args in [(5290102,3,'bypass'),(4710427,3,'stock'),(4806902,2,'stock'),
                 (5291602,1,'wide'),(5291603,7,'wide'),(5291603,8,'wide')]:
        trial(*args)
