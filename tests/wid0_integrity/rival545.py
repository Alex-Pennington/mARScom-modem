# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent common-gain projection for the worst deletion on 5441006.
Synthetic likelihood is diagnostic only and conditional on the known fade.
"""
from delay545 import CASES, freeze, times, np, reference, Path, support
from weight544 import whitening
from rank538 import design
from channel542 import generate
from delivered538 import OUT, prepare, unpack, word, json, sha256, os, subprocess


def replay(s,i,seed,words):
    p = Path('acquisition544')/str(seed)/str(s)
    t,order,original,digest,_ = json.loads((p/'receiver').read_text())
    assert original==seed
    n = (p/'audio').stat().st_size//8
    def encode(w):
        data = np.packbits(np.roll((w>>np.arange(40))&1,6)).tobytes()
        assert word(unpack(data.hex()))==w
        return data
    args = [OUT/'probe',t[0],'short',*t[1:9],i,order,'unused','unused']
    env = dict(os.environ,PAYLOAD524=str(s),NOISE526=str(seed))
    raw = subprocess.check_output(list(map(str,args)),env=env,input=b''.join(map(encode,words)))
    a = np.frombuffer(raw,'f8')
    assert sha256(a[:n]).hexdigest()==digest
    sd = np.sqrt(a[5*n])
    x = a[5*n+1:].reshape(len(words)+1,3*n)[:,:n]
    np.testing.assert_array_equal(a[2*n:3*n],x[0])
    np.testing.assert_array_equal(x[0],x[1])
    white = a[n:2*n]-x[0]
    np.testing.assert_allclose(white,generate([seed])[0][0,:n]*sd,atol=1e-11,rtol=0)
    delta = x[2:]-x[0]
    return np.linalg.norm(delta,axis=1)/(2*sd), ((delta**2).sum(1)-2*delta@white)/(2*sd**2)


def common(m,f,rows,k):
    # Direct least squares, no normal equations. Accumulate linear and
    # quadratic terms for all words via the 160 Walsh response columns.
    n = m.y.shape[1]
    coord = m.start+np.arange(n)
    t = times(m)
    base = m.bank.mean(1).sum(0).T
    x = np.column_stack((base,base*t[:,None],m.y[1]))
    bank = m.bank.reshape(160,2,n)
    filters = {}
    def w(size):
        if size not in filters:
            filters[size] = whitening(size,f,.001)
        return filters[size]
    energy = 0.
    h = []
    for j in range(40):
        where = coord//64==j
        op = w(where.sum())
        y = op@m.y[1,where]
        energy += np.vdot(y,y).real
        if j==k:
            continue
        train = np.ones(n,bool)
        for u in {k,j}:
            if u is not None:
                train &= (coord<64*u-m.guard)|(coord>=64*(u+1)+m.guard)
        pieces = []
        for q in range(40):
            keep = (coord//64==q)&train
            if keep.any():
                pieces.append(w(keep.sum())@x[keep])
        a = np.vstack(pieces)
        g = np.linalg.lstsq(a[:,:4],a[:,4],rcond=None)[0]
        gains = g[:2,None]+g[2:,None]*t[where]
        templates = (bank[:,:,where]*gains).sum(1)@op.T
        pred = rows@templates
        h.append((abs(pred-y)**2).sum(1))
    return np.array(h)*1000/energy


def audit():
    s,i,seed = CASES[0]
    models,pools,words,f,d = freeze(s,i,seed)
    j = np.flatnonzero(words==reference(s,i)).item()
    rows = design(words)
    rivals = []
    for lag,m in models.items():
        v = common(m,f,rows,10)
        gap = (v-v[:,j,None]).sum(0)
        gap[j] = np.inf
        l = gap.argmin()
        rivals.append(int(words[l]))
        both = [a for a,w in enumerate(words) if a!=j and support(pools[lag],w)=='11']
        print(lag,'refit',round(gap[l],5),'below truth',int((gap<0).sum()),
              'both rivals',len(both),'best',round(min(gap[both],default=np.inf),5),flush=True)
        if lag==d:
            np.testing.assert_allclose(gap[l],-2.85401,atol=.000006,rtol=0)
            pair = rows[[j,l]]
            nom = common(m,f,pair,None)
            delta = nom[:,1]-nom[:,0]
            print('nominal, interval 10, drop, refit effect',np.round(
                [delta.sum(),delta[10],np.delete(delta,10).sum(),gap[l]-np.delete(delta,10).sum()],5))
            print('different coded positions',int((pair[0]!=pair[1]).sum()//2),
                  'different at 10',bool(np.any(pair[0,40:44]!=pair[1,40:44])))
    assert len(set(rivals))==1
    distance,adv = replay(s,i,seed,[int(words[j]),rivals[0]])
    print('distance SD, truth nats',np.round([distance[0],adv[0]],5))


if __name__=='__main__':
    prepare()
    audit()
