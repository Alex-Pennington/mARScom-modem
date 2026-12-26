# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed grid gain transfer and pruning tests on the three signal words.
A recipient always scores its own pulses. Transferring a gain across
different path bases is a diagnostic intervention, not a refit.
"""
from prune548 import (fixtures, np, quadratic, score, rank, predict,
                      reference, original, closed, digits, process_time)


def main_effects(q):
    t = q.reshape(40,2,2)
    return (t.mean(1,keepdims=True)+t.mean(2,keepdims=True)
            -t.mean((1,2),keepdims=True)).reshape(40,4)


def basis(z):
    # Minimize expected squared waveform mismatch for iid uniform
    # Walsh digits. The mean and centered columns use no observations.
    avg = z.bank.mean(1)
    changes = (z.bank-avg[:,None]).transpose(0,1,3,2).reshape(-1,2)
    return np.vstack([avg.sum(0).T,changes/2])


def transfer(a,b):
    if a is b:
        return np.eye(2)
    x,y = basis(a),basis(b)
    coef,_,r,_ = np.linalg.lstsq(y,x,rcond=None)
    assert r==2
    return coef.T


def audit():
    for number,p,h,signal,noise in fixtures():
        if number==5472003:
            continue
        start = process_time()
        grid = signal+noise
        bank,old,f,rot,prior = h
        pools,raw = original(p,h,grid)
        target = reference(p.seed,4)
        print(number,'lags',p.z.lag,bank[0][0].lag,flush=True)
        for k,q in enumerate(raw):
            # Counterfactual width two, removing the interaction before
            # the reduction to bits. Rerank on unmodified joint scores.
            alt = closed(main_effects(q))[0]
            d = digits((alt[:,None]>>np.arange(40))&1)
            v = q[np.arange(40),d].sum(1)
            leader = int(alt[v.argmax()])
            print(k,'main rank, post errors',rank(main_effects(q),target,False)[0],
                  (leader^target).bit_count(),flush=True)
        for j,(z,_,_) in enumerate([bank[k] for k in (1,0,2)]):
            y = grid[j]*rot
            q,g = predict(z,y,f,prior)
            np.testing.assert_allclose(score(z,y,g,f),q,rtol=1e-9,atol=1e-7)
            # Rotate quadratic gains into the same frame without refitting,
            # then refit at the two-word carrier to isolate that change.
            gains = [quadratic(b,grid[j])*rot[:,None] for b in (p.z,z)]
            gains += [quadratic(b,y) for b in (p.z,z)]+[g]
            sources = [p.z,z,p.z,z,z]
            for k,b in enumerate((p.z,z)):
                np.testing.assert_allclose(score(b,y,gains[k]),raw[2*j+k],
                                           rtol=1e-8,atol=1e-8)
                transforms = [transfer(src,b) for src in (p.z,z)]
                mapped = [g0@transforms[int(src is z)] for src,g0 in zip(sources,gains)]
                for name,filter_hz in [('full',None),('interval',f)]:
                    result = []
                    for gain in mapped:
                        table = score(b,y,gain,filter_hz)
                        try:
                            result.append(tuple(rank(table,target,joint,200000)[0]
                                                for joint in (False,True)))
                        except RuntimeError:
                            u = closed(table)[0]
                            assert target not in u
                            result.append('max>2; cap')
                    print(j,k,name,result,flush=True)
        print('CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    audit()
