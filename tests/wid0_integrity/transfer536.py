# SPDX-License-Identifier: GPL-3.0-or-later
"""Predict a disputed word from the previous agreed word or the common
Walsh component. Hold samples, delay and candidate set fixed across fits."""
from pathlib import Path
from audit525 import matrix, digits
from rank535 import (np, ROOT, map529, block, BANDS, read, estimate, translate,
                     json, EPS, word, unpack, project, shape, patch)
from mix535 import entry


def passes(seed, index, folder, prefix):
    data = np.fromfile(folder/str(seed)/f'{prefix}.{index}',count=127)
    assert data[0]==index
    return tuple(map(word,data[7:].astype(int).reshape(3,40)))


def grid(seed,index,folder,prefix):
    with patch.object(map529,'root',folder):
        return map529.grid(seed,prefix,index)


def union(z,base,band,freq,pair):
    lists = [np.asarray(base)]
    for lag in pair:
        for model in (shape(z,band,freq,lag),shape(z,None,0,lag)):
            lists.extend(project(model,t)[0] for t in range(3))
    return np.unique(np.concatenate(lists))


def times(z):
    return (z.start+np.arange(z.y.shape[1])+.5)/1280-1


def estimate_gains(x,y,train,test,degree):
    basis = np.polynomial.legendre.legvander(train,degree)
    a = (x[:,:,None]*basis[:,None,:]).reshape(len(train),-1)
    coef,_,rank,_ = np.linalg.lstsq(a,y.T,rcond=None)
    assert rank==2*(degree+1)
    return np.einsum('pdt,nd->ptn',coef.reshape(2,degree+1,3),
                     np.polynomial.legendre.legvander(test,degree))


def methods(z,left,w):
    t = times(z)
    if left is not None:
        u = times(left)-2
        use = u > -1.5
        x = matrix(left,w)
        yield 'tail',estimate_gains(x[use],left.y[:,use],u[use],t,0)
        yield 'line',estimate_gains(x,left.y,u,t,1)
    common = z.bank.mean(axis=1).sum(axis=0).T
    yield 'common',estimate_gains(common,z.y,t,t,2)


def fixed(z,words,g):
    encoded = digits((words[:,None]>>np.arange(40))&1)
    rows = np.zeros((len(words),160))
    rows[np.arange(len(words))[:,None],4*np.arange(40)+encoded] = 1
    vals = []
    for j,y in enumerate(z.y):
        x = (z.bank*g[:,j]).sum(2).reshape(160,-1)
        rhs = 2*(x.conj()@y).real
        v = ((rhs-rows@(x.conj()@x.T).real)*rows).sum(1)
        energy = np.vdot(y,y).real
        for m in np.argsort(-v)[:2]:
            pred = (matrix(z,words[m])*g[:,j].T).sum(1)
            np.testing.assert_allclose(v[m],energy-np.linalg.norm(y-pred)**2,rtol=0,atol=1e-9)
        vals.append(v/energy)
    return np.stack(vals).T


def context(seed,i):
    p = ROOT/str(seed)
    stock = json.loads((p/'receiver').read_text())[4][0]
    folder,prefix = (Path('mix535/1'),'resume') if seed==5350502 and i==5 else (ROOT,'stock')
    r = read(seed)
    fits = estimate(r)
    b,d = fits[-1][:2]
    spec = entry(seed,stock)
    if isinstance(spec,str):
        pair = (-11,-10) if seed==5320602 else ((9,10) if seed==5351501 else (-10,-9))
        ds = [d]
    else:
        _,_,pair,ds = spec
    base = passes(seed,i,folder,prefix)
    prior = passes(seed,i-1,folder,prefix)
    z = grid(seed,i,folder,prefix)
    left = grid(seed,i-1,folder,prefix) if len(set(prior))==1 else None
    return r,BANDS[b],pair,ds,base,prior,z,left


def compare(seed,i):
    r,band,pair,ds,base,prior,z,left = context(seed,i)
    words = union(z,base,band,r.frequency,pair)
    print(seed,i,len(words),'prior agreement',left is not None,'delays',ds,flush=True)
    for d in ds:
        model = translate(z,band,r.frequency,d)
        prev = translate(left,band,r.frequency,d) if left is not None else None
        for label,g in methods(model,prev,prior[0]):
            v = fixed(model,words,g)
            a,b = (v[words==w][0] for w in base[:2])
            rival = v[~np.isin(words,base[:2])].max(0)
            picks = words[v.argmax(0)]
            truth = word(unpack((ROOT/str(seed)/'reference').read_text())[40*i:40*(i+1)])
            print(d,label,'refined rank',1+(v>b+EPS).sum(0),'over first',np.round(1000*(b-a),2),
                  'over rival',np.round(1000*(b-rival),2),'winner errors',
                  [int(w^truth).bit_count() for w in picks],flush=True)


if __name__=='__main__':
    for case in [(5350503,5),(5302203,2),(5300401,1),(5350502,5),(5310204,3),
                 (5320602,6),(5350501,4),(5350501,5),(5351501,7),(5351501,8)]:
        compare(*case)
