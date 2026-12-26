# SPDX-License-Identifier: GPL-3.0-or-later
"""Adjacent versus pooled native gain transfer on the six 545 word pairs.
Require both directions and all timings correct on every delivered pair.
Train using only the disputed full word. No decoder changes or bit output.
"""
from dataclasses import dataclass
from audit525 import digits, bits
from overrides545 import changes, stock, root, np, reference
from trace529 import json

METHODS = ('separate', 'common', 'matching')


@dataclass
class Pair:
    seed: int
    block: int
    delivered: bool
    before: int
    after: int
    z: object
    x: np.ndarray
    common: np.ndarray
    different: np.ndarray
    safe: np.ndarray
    segment: np.ndarray
    interior: np.ndarray

    def errors(self):
        truth = reference(self.seed,self.block)
        return tuple(int(w^truth).bit_count() for w in (self.before,self.after))


def pairs():
    for s,i,eom,a,b,_ in changes():
        _,_,_,_,[out] = json.loads((root/str(s)/'receiver').read_text())
        assert (i+1)*40 <= (out[3] if eom else 4*len(out[-1]))
        z = stock.grid(s,i,root,'stock')
        assert z.lag and z.step==96 and z.y.shape==(3,2496)
        x = np.stack([stock.matrix(z,w) for w in (a,b)])
        common = z.bank.mean(1).sum(0).T
        enc = digits(np.stack([bits(a),bits(b)]))
        unequal = enc[0]!=enc[1]
        k = np.arange(z.y.shape[1])
        different = unequal[(k+z.start)//64]
        # Mask the entire unequal interval and every sample where an
        # unequal digit changes either path, even if changes cancel in sum.
        support = different.copy()
        for j in np.flatnonzero(unequal):
            support |= (z.bank[j,enc[0,j]]!=z.bank[j,enc[1,j]]).any(0)
        safe = np.convolve(support.astype(int),np.ones(2*z.guard+1),'same')==0
        np.testing.assert_array_equal(x[0,safe],x[1,safe])
        interior = (k%96>=z.guard)&(k%96<96-z.guard)
        yield Pair(s,i,eom,a,b,z,x,common,different,safe,k//96,interior)


def fit(x,y):
    if len(x)<2:
        return None
    g,_,rank,_ = np.linalg.lstsq(x,y,rcond=None)
    return g if rank==2 else None


def predict(p,y,method,mask,test):
    if method=='matching':
        mask = mask&p.safe
    if method=='separate':
        gains = [fit(x[mask],y[mask]) for x in p.x]
    else:
        x = p.common if method=='common' else p.x[0]
        gains = [fit(x[mask],y[mask])]*2
    if any(g is None for g in gains):
        return None
    return np.stack([x[test]@g for x,g in zip(p.x,gains)])


def score(p,method,side,pooled):
    y = p.z.y.T[:,[1,0,2]]
    train = (p.segment%2==side)&p.interior
    test = (p.segment%2!=side)&p.different
    assert test.any() and not (train&test).any()
    energy = (abs(y[test])**2).sum(0)
    diff = np.zeros(3)
    missing = 0
    for k in ([None] if pooled else range(13)):
        take = test if pooled else test&(p.segment//2==k)
        if not take.any():
            continue
        use = train if pooled else train&(p.segment//2==k)
        pred = predict(p,y,method,use,take)
        if pred is None:
            missing += take.sum()
            continue
        loss = (abs(y[take]-pred)**2).sum(1)
        diff += loss[0]-loss[1]
    count = (train&p.safe).sum() if method=='matching' else train.sum()
    return count,missing,test.sum(),None if missing else 1000*diff/energy


def run():
    for p in pairs():
        print(p.seed,p.block,'delivery',p.delivered,'error pair',p.errors())
        for pooled in (False,True):
            for method in METHODS:
                scores = []
                for side in (0,1):
                    n,lost,total,v = score(p,method,side,pooled)
                    scores.append((int(n),int(lost),int(total),None if v is None else v.round(3).tolist()))
                print('pooled' if pooled else 'local',method,scores)


if __name__=='__main__':
    run()
